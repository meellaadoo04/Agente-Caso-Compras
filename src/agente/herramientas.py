"""Herramientas del agente ligadas al empleado autenticado.

La unidad del empleado limita proveedores y contratos antes de que los datos
lleguen al motor de reglas o al LLM. La unidad nunca se recibe del texto libre.
"""

from datetime import date

from agente.modelos import (
    Borrador,
    DatosEvaluacion,
    Decision,
    Empleado,
    Proveedor,
    SolicitudCompra,
    TipoDecision,
)
from agente.reglas import evaluar_ruta
from agente.repositorio import Repositorio


class Herramientas:
    """Expone operaciones seguras ligadas a un empleado autenticado.

    La unidad se obtiene una sola vez desde el empleado y se añade a todas las
    consultas sensibles. Así el LLM solo recibe texto, nunca puede ampliar permisos.
    """

    def __init__(self, repositorio: Repositorio, empleado: Empleado) -> None:
        """Inicializa herramientas con repositorio y empleado conocido.

        Parámetros:
            repositorio: Adaptador que implementa el protocolo de datos.
            empleado: Usuario autenticado cuya unidad será el límite de acceso.

        Por qué existe:
            Vincula permisos a identidad verificada, no a contenido generado por IA.
        """

        self.repositorio = repositorio
        self.empleado = empleado

    def buscar_proveedor(self, nombre_o_nif: str) -> Proveedor | None:
        """Busca un proveedor solo dentro de la unidad del empleado."""

        return self.repositorio.buscar_proveedor(nombre_o_nif, self.empleado.unidad)

    def comprobar_lista_negra(self, proveedor_id: str) -> bool:
        """Comprueba si un proveedor localizado está bloqueado en la unidad."""

        proveedor = self.repositorio.buscar_proveedor_por_id(
            proveedor_id,
            self.empleado.unidad,
        )
        return proveedor is not None and proveedor.en_lista_negra

    def buscar_contratos(self, proveedor_id: str, categoria: str) -> list:
        """Busca contratos visibles para el proveedor y la categoría."""

        return self.repositorio.buscar_contratos(
            proveedor_id,
            categoria,
            self.empleado.unidad,
        )

    def evaluar_ruta(self, solicitud: SolicitudCompra) -> Decision:
        """Recopila datos visibles y ejecuta el motor puro de reglas.

        Parámetros:
            solicitud: Datos estructurados de la compra actual.

        Devuelve:
            Decisión determinista calculada por el motor.
        """

        proveedor = self.buscar_proveedor(solicitud.proveedor)
        fecha_solicitud = solicitud.fecha or date.today()

        if proveedor is None:
            datos = DatosEvaluacion(
                importe=solicitud.importe,
                fecha_solicitud=fecha_solicitud,
                proveedor=None,
                contratos_vigentes=[],
                compras_previas=[],
                parametro=None,
            )
            return evaluar_ruta(datos)

        contratos = self.buscar_contratos(proveedor.id, solicitud.categoria)
        compras = self.repositorio.buscar_compras(
            proveedor.id,
            solicitud.categoria,
            self.empleado.unidad,
        )
        parametro = self.repositorio.buscar_parametro(
            self.empleado.unidad,
            solicitud.categoria,
        )
        datos = DatosEvaluacion(
            importe=solicitud.importe,
            fecha_solicitud=fecha_solicitud,
            proveedor=proveedor,
            contratos_vigentes=contratos,
            compras_previas=compras,
            parametro=parametro,
        )
        return evaluar_ruta(datos)

    def crear_borrador(
        self,
        solicitud: SolicitudCompra,
        decision: Decision,
        aprobado_por_usuario: bool,
    ) -> Borrador | None:
        """Construye un borrador solo con aprobación explícita y sin envío.

        Parámetros:
            solicitud: Datos de la compra para redactar el borrador.
            decision: Resultado que debe reflejarse en el texto.
            aprobado_por_usuario: Bandera aprobada por el usuario, no por el LLM.

        Devuelve:
            Borrador construido o None si no está aprobado o está bloqueado.
        """

        if not aprobado_por_usuario:
            return None
        if decision.tipo == TipoDecision.BLOQUEADO:
            return None

        asunto = f"Solicitud de compra - {solicitud.proveedor}"
        cuerpo = (
            f"Proveedor: {solicitud.proveedor}\n"
            f"Categoría: {solicitud.categoria}\n"
            f"Importe: {solicitud.importe:.2f} €\n"
            f"Decisión: {decision.tipo.value}\n"
            f"Motivo: {decision.motivo}"
        )
        return Borrador(asunto=asunto, cuerpo=cuerpo)
