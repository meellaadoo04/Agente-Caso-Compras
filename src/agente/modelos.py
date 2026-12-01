"""Modelos del dominio y tipos de decisión usados por el proyecto.

Define dataclasses frozen para que los datos pasados entre repositorio, reglas
LLM y API sean simples de construir y fáciles de defender en una entrevista.
"""

from dataclasses import dataclass
from datetime import date
from enum import Enum


class TipoDecision(str, Enum):
    """Tipos posibles de decisión que puede tomar el motor de reglas.

    Los valores representan rutas de compra o estados de revisión; no incluyen
    textos libres, para mantener la lógica determinista y auditable.
    """

    RUTA_MENOR = "RUTA_MENOR"
    RUTA_LICITADA = "RUTA_LICITADA"
    BLOQUEADO = "BLOQUEADO"
    REVISION_MANUAL = "REVISION_MANUAL"


@dataclass(frozen=True)
class Empleado:
    """Empleado que realiza una solicitud de compra.

    Parámetros:
        id: Identificador único del empleado.
        nombre: Nombre ficticio mostrado en la aplicación.
        unidad: Unidad de negocio que limita proveedores y contratos.
        rol: Rol organizativo usado como dato informativo.

    Devuelve: Una representación inmutable del empleado.
    """

    id: str
    nombre: str
    unidad: str
    rol: str


@dataclass(frozen=True)
class Proveedor:
    """Proveedor registrado dentro de una unidad de negocio.

    Parámetros:
        id: Identificador único del proveedor.
        nombre: Nombre ficticio del proveedor.
        nif: NIF ficticio o None si faltan datos obligatorios.
        categoria: Categoría principal asociada al proveedor.
        unidad: Unidad propietaria del proveedor.
        en_lista_negra: Indica si la compra debe bloquearse.

    Devuelve: Una representación inmutable del proveedor.
    """

    id: str
    nombre: str
    nif: str | None
    categoria: str
    unidad: str
    en_lista_negra: bool


@dataclass(frozen=True)
class Contrato:
    """Contrato existente entre un proveedor y una unidad.

    Parámetros:
        id: Identificador único del contrato.
        proveedor_id: Identificador del proveedor contratado.
        unidad: Unidad a la que pertenece el contrato.
        categoria: Categoría de compra cubierta por el contrato.
        fecha_inicio: Primera fecha de vigencia.
        fecha_fin: Última fecha de vigencia.
        estado: Estado textual del contrato.

    Devuelve: Una representación inmutable del contrato.
    """

    id: str
    proveedor_id: str
    unidad: str
    categoria: str
    fecha_inicio: date
    fecha_fin: date
    estado: str


@dataclass(frozen=True)
class Compra:
    """Compra previa realizada por un empleado.

    Parámetros:
        id: Identificador único de la compra.
        empleado_id: Empleado que realizó la compra.
        proveedor_id: Proveedor utilizado en la compra.
        categoria: Categoría de la compra.
        unidad: Unidad dentro de la que se registró.
        importe: Importe de la compra en euros.
        fecha: Fecha de la compra.

    Devuelve: Una representación inmutable de la compra.
    """

    id: str
    empleado_id: str
    proveedor_id: str
    categoria: str
    unidad: str
    importe: float
    fecha: date


@dataclass(frozen=True)
class Parametro:
    """Parámetros de decisión para una unidad y categoría.

    Parámetros:
        unidad: Unidad a la que aplican los parámetros.
        categoria: Categoría a la que aplican los parámetros.
        umbral: Importe a partir del cual se requiere licitación.
        ventana_dias: Número de días incluidos al buscar fraccionamiento.

    Devuelve: Una representación inmutable de los parámetros.
    """

    unidad: str
    categoria: str
    umbral: float
    ventana_dias: int


@dataclass(frozen=True)
class Decision:
    """Resultado de evaluar una solicitud de compra.

    Parámetros:
        tipo: Tipo determinista de decisión.
        motivo: Explicación breve de por qué se eligió la decisión.
        pasos: Lista de acciones que debe seguir el empleado.

    Devuelve: Una decisión completa que puede mostrarse por API o al LLM.
    """

    tipo: TipoDecision
    motivo: str
    pasos: list[str]


@dataclass(frozen=True)
class DatosEvaluacion:
    """Datos completos necesarios para ejecutar el motor de reglas.

    Parámetros:
        importe: Importe de la solicitud actual.
        fecha_solicitud: Fecha de la solicitud.
        proveedor: Proveedor encontrado o None si no existe.
        contratos_vigentes: Contratos compatibles encontrados en la unidad.
        compras_previas: Compras previas usadas para detectar fraccionamiento.
        parametro: Umbral y ventana aplicables o None si faltan.

    Devuelve: Datos puros que permiten evaluar sin acceder a bases de datos.
    """

    importe: float
    fecha_solicitud: date
    proveedor: Proveedor | None
    contratos_vigentes: list[Contrato]
    compras_previas: list[Compra]
    parametro: Parametro | None


@dataclass(frozen=True)
class SolicitudCompra:
    """Datos de una solicitud recibida desde la API.

    Parámetros:
        proveedor: Nombre o NIF proporcionado por el usuario.
        categoria: Categoría de la compra solicitada.
        importe: Importe positivo de la compra.
        mensaje: Texto libre que solo podrá usarse para redactar una explicación.
        aprobar_borrador: Indica si el usuario aprobó explícitamente el borrador.
        fecha: Fecha de la solicitud o None para que la API aplique una fecha dada.

    Devuelve:
        Una solicitud simple que separa datos de negocio del texto conversacional.
    """

    proveedor: str
    categoria: str
    importe: float
    mensaje: str = ""
    aprobar_borrador: bool = False
    fecha: date | None = None


@dataclass(frozen=True)
class Borrador:
    """Borrador de correo construido por el agente sin enviarlo.

    Parámetros:
        asunto: Asunto propuesto para el correo.
        cuerpo: Texto propuesto y pendiente de envío externo.

    Devuelve:
        Un objeto que representa texto generado, nunca una operación de envío.
    """

    asunto: str
    cuerpo: str


@dataclass(frozen=True)
class ConsultaAgente:
    """Consulta estructurada recibida por el agente.

    Parámetros:
        usuario_id: Identificador del empleado que realiza la consulta.
        proveedor: Nombre o NIF del proveedor solicitado.
        categoria: Categoría de compra.
        importe: Importe positivo de la solicitud.
        mensaje: Texto libre usado únicamente al redactar la respuesta.
        aprobar_borrador: Indica aprobación explícita del usuario.
        fecha: Fecha opcional de la solicitud.

    Devuelve:
        Una consulta separada del modelo HTTP y validada antes de llegar al agente.
    """

    usuario_id: str
    proveedor: str
    categoria: str
    importe: float
    mensaje: str = ""
    aprobar_borrador: bool = False
    fecha: date | None = None


@dataclass(frozen=True)
class RespuestaConsulta:
    """Respuesta completa devuelta por el agente a una consulta.

    Parámetros:
        decision: Tipo de decisión determinista.
        motivo: Motivo de la decisión.
        pasos: Acciones recomendadas.
        respuesta: Texto redactado por el LLM sobre la decisión.
        borrador: Borrador opcional aprobado por el usuario.

    Devuelve:
        Resultado que puede convertirse directamente en JSON por FastAPI.
    """

    decision: TipoDecision
    motivo: str
    pasos: list[str]
    respuesta: str
    borrador: Borrador | None = None
