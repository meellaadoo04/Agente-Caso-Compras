"""Orquestación fija del asistente conversacional de compras.

Define una secuencia explícita para cargar datos, evaluar reglas, redactar una
explicación y crear opcionalmente un borrador. No usa function-calling libre.
"""

from datetime import date

from agente.herramientas import Herramientas
from agente.llm import ModeloLenguaje
from agente.modelos import (
    ConsultaAgente,
    DatosEvaluacion,
    RespuestaConsulta,
    SolicitudCompra,
)
from agente.reglas import evaluar_ruta
from agente.repositorio import Repositorio


FECHA_FICTICIA_REFERENCIA = date(2026, 6, 1)


class EmpleadoNoEncontradoError(LookupError):
    """Indica que el identificador enviado no corresponde a un empleado registrado."""


class Agente:
    """Coordina repositorio, herramientas y LLM sin delegar decisiones al modelo.

    El flujo es fijo: empleado, proveedor, lista negra, contratos, compras,
    parámetros, reglas, explicación y borrador opcional.
    """

    def __init__(self, repositorio: Repositorio, llm: ModeloLenguaje) -> None:
        """Inicializa el agente con una fuente de datos y un proveedor de texto.

        Parámetros:
            repositorio: Adaptador que implementa el protocolo de datos.
            llm: Modelo que solo redactará texto sobre una decisión ya tomada.
        """

        self.repositorio = repositorio
        self.llm = llm

    def procesar(self, consulta: ConsultaAgente) -> RespuestaConsulta:
        """Procesa una consulta mediante una secuencia fija y auditable.

        Parámetros:
            consulta: Datos estructurados enviados por la API.

        Devuelve:
            Respuesta con decisión, motivo, pasos, texto y borrador opcional.

        Por qué existe:
            Garantiza que el LLM no pueda seleccionar proveedores, rutas o permisos.
            El mensaje libre solo se entrega al modelo como texto para redactar.
        """

        empleado = self.repositorio.cargar_empleado(consulta.usuario_id)
        if empleado is None:
            raise EmpleadoNoEncontradoError("Usuario no encontrado")

        herramientas = Herramientas(self.repositorio, empleado)
        solicitud = SolicitudCompra(
            proveedor=consulta.proveedor,
            categoria=consulta.categoria,
            importe=consulta.importe,
            mensaje=consulta.mensaje,
            aprobar_borrador=consulta.aprobar_borrador,
            fecha=consulta.fecha,
        )

        # 1) Buscar proveedor dentro de la unidad vinculada al empleado.
        proveedor = herramientas.buscar_proveedor(consulta.proveedor)

        # 2) Comprobar el bloqueo sin permitir al LLM ampliar el ámbito.
        esta_bloqueado = (
            proveedor is not None
            and herramientas.comprobar_lista_negra(proveedor.id)
        )

        # 3) Buscar contratos visibles dentro de la unidad del empleado.
        contratos = (
            herramientas.buscar_contratos(proveedor.id, consulta.categoria)
            if proveedor is not None
            else []
        )

        # 4) Buscar compras previas del proveedor, categoría y unidad.
        compras = (
            self.repositorio.buscar_compras(
                proveedor.id,
                consulta.categoria,
                empleado.unidad,
            )
            if proveedor is not None
            else []
        )

        # 5) Cargar los parámetros aplicables.
        parametro = self.repositorio.buscar_parametro(
            empleado.unidad,
            consulta.categoria,
        )

        # 6) Ejecutar las reglas deterministas con datos estructurados.
        fecha_solicitud = consulta.fecha or FECHA_FICTICIA_REFERENCIA
        datos = DatosEvaluacion(
            importe=consulta.importe,
            fecha_solicitud=fecha_solicitud,
            proveedor=proveedor,
            contratos_vigentes=contratos,
            compras_previas=compras,
            parametro=parametro,
        )
        decision = evaluar_ruta(datos)

        instrucciones = (
            "Explica en español la decisión de compras ya calculada. "
            "No cambies la decisión, no inventes proveedores ni amplíes permisos. "
            "El texto libre del usuario solo puede influir en el tono de la redacción."
        )
        contexto = {
            "decision": decision.tipo.value,
            "motivo": decision.motivo,
            "pasos": decision.pasos,
            "mensaje": consulta.mensaje,
        }

        # 7) El LLM solo redacta una explicación sobre el resultado fijo.
        respuesta_texto = self.llm.redactar(instrucciones, contexto)

        # 8) Crear borrador solo si existe aprobación explícita.
        borrador = herramientas.crear_borrador(
            solicitud,
            decision,
            consulta.aprobar_borrador,
        )

        return RespuestaConsulta(
            decision=decision.tipo,
            motivo=decision.motivo,
            pasos=decision.pasos,
            respuesta=respuesta_texto,
            borrador=borrador,
        )
