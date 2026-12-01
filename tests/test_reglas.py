"""Pruebas del motor puro de reglas de compra.

Construye todos los datos manualmente para comprobar el orden de evaluación
sin SQLite, fechas del sistema ni llamadas a un LLM.
"""

from datetime import date, timedelta

from agente.modelos import (
    Compra,
    Contrato,
    DatosEvaluacion,
    Parametro,
    Proveedor,
    TipoDecision,
)
from agente.reglas import evaluar_ruta


FECHA_SOLICITUD = date(2026, 6, 1)


def crear_proveedor(
    proveedor_id: str = "PROV-NUEVO",
    nif: str | None = "FICT000002",
    en_lista_negra: bool = False,
) -> Proveedor:
    """Construye un proveedor ficticio reutilizable en las pruebas.

    Parámetros:
        proveedor_id: Identificador del proveedor.
        nif: NIF válido o None para probar datos incompletos.
        en_lista_negra: Indica si el proveedor está bloqueado.

    Devuelve:
        Un proveedor inmutable del dominio.
    """

    return Proveedor(
        id=proveedor_id,
        nombre="Proveedor Ficticio",
        nif=nif,
        categoria="informatica",
        unidad="UNIDAD_A",
        en_lista_negra=en_lista_negra,
    )


def crear_parametro() -> Parametro:
    """Construye los parámetros estándar usados por los casos dorados.

    Devuelve:
        Parámetro con umbral de 25.000 € y ventana inclusiva de 60 días.
    """

    return Parametro(
        unidad="UNIDAD_A",
        categoria="informatica",
        umbral=25000.0,
        ventana_dias=60,
    )


def test_c1_contrato_vigente_ruta_menor_sin_4_ofertas() -> None:
    """Comprueba que un contrato vigente evita solicitar cuatro ofertas."""

    proveedor = crear_proveedor("PROV-CONTRATO")
    contrato = Contrato(
        id="CONTRATO-C1",
        proveedor_id=proveedor.id,
        unidad="UNIDAD_A",
        categoria="informatica",
        fecha_inicio=date(2026, 1, 1),
        fecha_fin=date(2026, 12, 31),
        estado="VIGENTE",
    )
    datos = DatosEvaluacion(10000.0, FECHA_SOLICITUD, proveedor, [contrato], [], crear_parametro())

    decision = evaluar_ruta(datos)

    assert decision.tipo == TipoDecision.RUTA_MENOR
    assert "no solicitar 4 ofertas" in decision.pasos


def test_c2_proveedor_nuevo_ruta_menor_con_4_ofertas() -> None:
    """Comprueba que un proveedor desconocido sin contrato necesita ofertas."""

    datos = DatosEvaluacion(
        10000.0,
        FECHA_SOLICITUD,
        crear_proveedor(),
        [],
        [],
        crear_parametro(),
    )

    decision = evaluar_ruta(datos)

    assert decision.tipo == TipoDecision.RUTA_MENOR
    assert decision.pasos == ["solicitar mínimo 4 ofertas"]


def test_c3_lista_negra_bloqueado() -> None:
    """Comprueba que la lista negra prevalece sobre todas las demás reglas."""

    datos = DatosEvaluacion(
        50000.0,
        FECHA_SOLICITUD,
        crear_proveedor("PROV-BLOQUEADO", en_lista_negra=True),
        [],
        [],
        crear_parametro(),
    )

    decision = evaluar_ruta(datos)

    assert decision.tipo == TipoDecision.BLOQUEADO
    assert decision.pasos[0] == "rechazar la compra"


def test_c4_fraccionamiento_40_dias_licitada() -> None:
    """Comprueba que una compra previa de 40 días suma con la actual."""

    proveedor = crear_proveedor("PROV-FRACC-40")
    compra_previa = Compra(
        id="COMP-C4",
        empleado_id="EMP-A1",
        proveedor_id=proveedor.id,
        categoria="informatica",
        unidad="UNIDAD_A",
        importe=20000.0,
        fecha=FECHA_SOLICITUD - timedelta(days=40),
    )
    datos = DatosEvaluacion(
        15000.0,
        FECHA_SOLICITUD,
        proveedor,
        [],
        [compra_previa],
        crear_parametro(),
    )

    decision = evaluar_ruta(datos)

    assert decision.tipo == TipoDecision.RUTA_LICITADA
    assert "fraccionamiento" in decision.motivo


def test_c5_fuera_de_ventana_75_dias_menor() -> None:
    """Comprueba que una compra de hace 75 días no entra en el cálculo."""

    proveedor = crear_proveedor("PROV-FRACC-75")
    compra_previa = Compra(
        id="COMP-C5",
        empleado_id="EMP-A1",
        proveedor_id=proveedor.id,
        categoria="informatica",
        unidad="UNIDAD_A",
        importe=20000.0,
        fecha=FECHA_SOLICITUD - timedelta(days=75),
    )
    datos = DatosEvaluacion(
        15000.0,
        FECHA_SOLICITUD,
        proveedor,
        [],
        [compra_previa],
        crear_parametro(),
    )

    decision = evaluar_ruta(datos)

    assert decision.tipo == TipoDecision.RUTA_MENOR


def test_c7_sin_nif_revision_manual() -> None:
    """Comprueba que un NIF ausente activa revisión manual fail-closed."""

    datos = DatosEvaluacion(
        10000.0,
        FECHA_SOLICITUD,
        crear_proveedor("PROV-SIN-NIF", nif=None),
        [],
        [],
        crear_parametro(),
    )

    decision = evaluar_ruta(datos)

    assert decision.tipo == TipoDecision.REVISION_MANUAL


def test_c8_exactamente_25000_licitada() -> None:
    """Comprueba que el umbral se incluye: exactamente 25.000 activa licitación."""

    datos = DatosEvaluacion(
        25000.0,
        FECHA_SOLICITUD,
        crear_proveedor(),
        [],
        [],
        crear_parametro(),
    )

    decision = evaluar_ruta(datos)

    assert decision.tipo == TipoDecision.RUTA_LICITADA


def test_frontera_exactamente_60_dias_cuenta_en_ventana() -> None:
    """Comprueba que una compra exactamente a 60 días entra en el cálculo."""

    compra_previa = Compra(
        id="COMP-FRONTERA-60",
        empleado_id="EMP-A1",
        proveedor_id="PROV-FRACC-40",
        categoria="informatica",
        unidad="UNIDAD_A",
        importe=10000.0,
        fecha=FECHA_SOLICITUD - timedelta(days=60),
    )
    datos = DatosEvaluacion(
        15000.0,
        FECHA_SOLICITUD,
        crear_proveedor("PROV-FRACC-40"),
        [],
        [compra_previa],
        crear_parametro(),
    )

    decision = evaluar_ruta(datos)

    assert decision.tipo == TipoDecision.RUTA_LICITADA
