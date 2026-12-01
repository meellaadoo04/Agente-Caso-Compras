"""API HTTP FastAPI del asistente de compras.

Expone consulta de rutas y una sonda de salud. En producción el usuario
vendría del token Entra ID; aquí el usuario_id del body es una simplificación.
"""

import os
from datetime import date

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from agente.agente import Agente, EmpleadoNoEncontradoError
from agente.llm import crear_llm
from agente.modelos import ConsultaAgente
from agente.repositorio import RepositorioSQLite


class ConsultaEntrada(BaseModel):
    """Payload HTTP validado antes de construir la consulta del agente.

    Extrae solo campos conocidos y rechaza propiedades adicionales para evitar
    que el cliente pueda introducir datos no previstos en el contrato.
    """

    model_config = ConfigDict(extra="forbid")

    usuario_id: str
    proveedor: str
    categoria: str
    importe: float = Field(gt=0)
    mensaje: str = Field(default="", max_length=1000)
    aprobar_borrador: bool = False
    fecha: date | None = None


class BorradorSalida(BaseModel):
    """Representación JSON de un borrador que nunca se envía."""

    asunto: str
    cuerpo: str


class RespuestaSalida(BaseModel):
    """Payload público devuelto por POST /consulta."""

    decision: str
    motivo: str
    pasos: list[str]
    respuesta: str
    borrador: BorradorSalida | None = None


app = FastAPI(title="Agente de compras", version="0.1.0")


def obtener_ruta_bd() -> str:
    """Obtiene la ruta SQLite desde RUTA_BD o usa la base local por defecto."""

    return os.environ.get("RUTA_BD", "data/compras.db")


@app.post("/consulta", response_model=RespuestaSalida)
def consultar(consulta: ConsultaEntrada) -> RespuestaSalida:
    """Procesa una consulta mediante el agente y devuelve una decisión segura.

    El usuario_id de este ejemplo sale del body; en producción vendría del token
    de Entra ID y no podría ser elegido libremente por el cliente.
    """

    repositorio = RepositorioSQLite(obtener_ruta_bd())
    agente = Agente(repositorio, crear_llm())
    consulta_interna = ConsultaAgente(
        usuario_id=consulta.usuario_id,
        proveedor=consulta.proveedor,
        categoria=consulta.categoria,
        importe=consulta.importe,
        mensaje=consulta.mensaje,
        aprobar_borrador=consulta.aprobar_borrador,
        fecha=consulta.fecha,
    )

    try:
        respuesta = agente.procesar(consulta_interna)
    except EmpleadoNoEncontradoError as error:
        raise HTTPException(status_code=404, detail="Usuario no encontrado") from error

    borrador = None
    if respuesta.borrador is not None:
        borrador = BorradorSalida(
            asunto=respuesta.borrador.asunto,
            cuerpo=respuesta.borrador.cuerpo,
        )

    return RespuestaSalida(
        decision=respuesta.decision.value,
        motivo=respuesta.motivo,
        pasos=respuesta.pasos,
        respuesta=respuesta.respuesta,
        borrador=borrador,
    )


@app.get("/salud")
def salud() -> dict[str, str]:
    """Devuelve el estado básico para una sonda de Azure."""

    return {"estado": "ok"}
