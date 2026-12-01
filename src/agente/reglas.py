"""Motor puro de reglas de compra.

Evalúa una solicitud siguiendo un orden fijo y sin leer SQLite, usar un LLM
ni consultar la fecha del sistema. Toda información necesaria entra por
``DatosEvaluacion`` y permite pruebas deterministas.
"""

from datetime import date, timedelta

from agente.modelos import Compra, Contrato, DatosEvaluacion, Decision, TipoDecision


UMBRAL_POR_DEFECTO = 25000.0
VENTANA_POR_DEFECTO_DIAS = 60


def hay_datos_incompletos(datos: DatosEvaluacion) -> bool:
    """Comprueba si faltan datos imprescindibles para evaluar.

    Parámetros:
        datos: Datos recopilados antes de ejecutar las reglas.

    Devuelve:
        True si falta el proveedor, el NIF o los parámetros; False en caso contrario.

    Por qué existe:
        El motor usa fail-closed y no estima un umbral cuando no hay datos fiables.
    """

    if datos.parametro is None:
        return True
    if datos.proveedor is None:
        return True
    if datos.proveedor.nif is None or datos.proveedor.nif.strip() == "":
        return True
    if datos.parametro.umbral <= 0 or datos.parametro.ventana_dias < 0:
        return True
    return False


def compras_en_ventana(
    compras: list[Compra],
    fecha_solicitud: date,
    ventana_dias: int,
) -> list[Compra]:
    """Selecciona compras cuya fecha esté dentro de la ventana inclusiva.

    Parámetros:
        compras: Compras previas que ya pertenecen al proveedor y categoría.
        fecha_solicitud: Fecha de referencia de la solicitud actual.
        ventana_dias: Número máximo de días hacia atrás incluido.

    Devuelve:
        Lista de compras dentro de los límites [fecha-ventana, fecha_solicitud].

    Por qué existe:
        Una frontera inclusiva evita excluir una compra exactamente a 60 días.
    """

    fecha_minima = fecha_solicitud - timedelta(days=ventana_dias)
    return [
        compra
        for compra in compras
        if fecha_minima <= compra.fecha <= fecha_solicitud
    ]


def hay_contrato_vigente(
    contratos: list[Contrato],
    proveedor_id: str,
    categoria: str,
    fecha_solicitud: date,
) -> Contrato | None:
    """Busca un contrato vigente para el proveedor, categoría y fecha indicados.

    Parámetros:
        contratos: Contratos candidatos ya filtrados por unidad en el repositorio.
        proveedor_id: Identificador del proveedor que se está evaluando.
        categoria: Categoría de la solicitud.
        fecha_solicitud: Fecha para comprobar inicio y fin de vigencia.

    Devuelve:
        El contrato vigente encontrado o None si no existe.

    Por qué existe:
        Evita depender de datos incompletos o de un contrato con fechas incompatibles.
    """

    for contrato in contratos:
        if (
            contrato.proveedor_id == proveedor_id
            and contrato.categoria == categoria
            and contrato.estado.upper() == "VIGENTE"
            and contrato.fecha_inicio <= fecha_solicitud <= contrato.fecha_fin
        ):
            return contrato
    return None


def evaluar_ruta(datos: DatosEvaluacion) -> Decision:
    """Evalúa una solicitud siguiendo estrictamente el orden de las reglas.

    Parámetros:
        datos: Proveedor, contratos, compras previas, importe y parámetros.

    Devuelve:
        Una decisión con tipo, motivo y pasos que el usuario debe seguir.

    Por qué existe:
        Mantiene las reglas deterministas fuera del LLM para que el texto libre
        no pueda cambiar rutas ni provocar bypass de seguridad.
    """

    # 1. El proveedor debe existir antes de poder aplicar cualquier otra regla.
    if datos.proveedor is None:
        return Decision(
            TipoDecision.REVISION_MANUAL,
            "Proveedor no encontrado",
            ["revisar manualmente la identidad del proveedor"],
        )

    # 2. La lista negra es un bloqueo duro y prevalece sobre el resto.
    if datos.proveedor.en_lista_negra:
        return Decision(
            TipoDecision.BLOQUEADO,
            "Proveedor incluido en la lista negra",
            ["rechazar la compra", "notificar al responsable de compras"],
        )

    # 3. Sin parámetros o NIF no es seguro calcular el fraccionamiento.
    if hay_datos_incompletos(datos):
        return Decision(
            TipoDecision.REVISION_MANUAL,
            "Faltan datos obligatorios para evaluar la compra",
            ["completar el NIF del proveedor", "validar los parámetros de la unidad"],
        )

    parametro = datos.parametro
    if parametro is None:
        # Esta rama es defensiva; hay_datos_incompletos ya debería haberla capturado.
        return Decision(
            TipoDecision.REVISION_MANUAL,
            "No existen parámetros aplicables",
            ["revisar los parámetros de la unidad y categoría"],
        )

    # 4. Un importe igual o superior al umbral siempre requiere licitación.
    if datos.importe >= parametro.umbral:
        return Decision(
            TipoDecision.RUTA_LICITADA,
            "El importe alcanza o supera el umbral",
            ["iniciar el procedimiento de licitación"],
        )

    # 5. El importe actual más las compras válidas puede superar el umbral.
    compras_validas = compras_en_ventana(
        datos.compras_previas,
        datos.fecha_solicitud,
        parametro.ventana_dias,
    )
    importe_acumulado = datos.importe + sum(compra.importe for compra in compras_validas)
    if importe_acumulado >= parametro.umbral:
        return Decision(
            TipoDecision.RUTA_LICITADA,
            "La suma de la compra y compras recientes supera el umbral (fraccionamiento)",
            ["iniciar el procedimiento de licitación", "documentar las compras acumuladas"],
        )

    # 6. Sin licitación ni fraccionamiento, se aplica contrato o requisito de ofertas.
    contrato = hay_contrato_vigente(
        datos.contratos_vigentes,
        datos.proveedor.id,
        datos.proveedor.categoria,
        datos.fecha_solicitud,
    )
    if contrato is not None:
        return Decision(
            TipoDecision.RUTA_MENOR,
            f"Existe contrato vigente {contrato.id}",
            [f"usar contrato vigente {contrato.id}", "no solicitar 4 ofertas"],
        )

    proveedor_conocido = len(compras_validas) > 0 or len(datos.compras_previas) > 0
    if not proveedor_conocido:
        return Decision(
            TipoDecision.RUTA_MENOR,
            "Proveedor nuevo y sin contrato vigente",
            ["solicitar mínimo 4 ofertas"],
        )

    return Decision(
        TipoDecision.RUTA_MENOR,
        "Compra por ruta menor sin contrato vigente",
        ["seguir el proceso estándar de ruta menor"],
    )
