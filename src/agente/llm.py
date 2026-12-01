"""Abstracción del modelo de lenguaje y sus implementaciones.

El LLM solo redacta textos explicativos. Nunca decide rutas, permisos o herramientas.
"""

import os
from typing import Protocol


class ModeloLenguaje(Protocol):
    """Interfaz mínima que debe implementar cualquier proveedor de lenguaje.

    El método recibe instrucciones y contexto estructurado, evitando acceso directo
    a bases de datos, herramientas o reglas de negocio.
    """

    def redactar(self, instrucciones: str, contexto: dict) -> str:
        """Redacta texto según instrucciones y contexto ya calculado."""
        ...


class LLMFalso:
    """Modelo determinista usado por tests y ejecución local sin credenciales.

    Devuelve una plantilla estable para que las pruebas no dependan de red ni
    de variaciones propias de un modelo externo.
    """

    def redactar(self, instrucciones: str, contexto: dict) -> str:
        """Genera una explicación fija con la decisión recibida.

        Parámetros:
            instrucciones: Texto operativo preparado por el agente.
            contexto: Datos ya calculados que incluyen decisión y pasos.

        Devuelve:
            Respuesta textual determinista.
        """

        decision = contexto.get("decision", "SIN_DECISION")
        motivo = contexto.get("motivo", "Sin motivo")
        mensaje = contexto.get("mensaje", "")
        respuesta = f"Decisión: {decision}. Motivo: {motivo}."
        if isinstance(mensaje, str) and mensaje.strip():
            respuesta += f" Nota del usuario considerada solo para la redacción: {mensaje.strip()}"
        return respuesta


class LLMAzureOpenAI:
    """Adaptador opcional hacia Azure OpenAI.

    Lee credenciales y endpoint desde variables de entorno y aplica las reglas
    de despliegue definidas fuera del código de la aplicación.
    """

    def __init__(self) -> None:
        """Inicializa Azure OpenAI leyendo configuración y cargando el SDK.

        Importa `openai` dentro del constructor para que el modo falso siga
        funcionando aunque el extra `[azure]` no esté instalado.
        """

        from openai import AzureOpenAI

        endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT")
        api_key = os.environ.get("AZURE_OPENAI_API_KEY")
        deployment = os.environ.get("AZURE_OPENAI_DEPLOYMENT")
        if not endpoint or not api_key or not deployment:
            raise RuntimeError(
                "Faltan AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY o AZURE_OPENAI_DEPLOYMENT"
            )

        self.deployment = deployment
        self.cliente = AzureOpenAI(
            azure_endpoint=endpoint,
            api_key=api_key,
            api_version="2024-10-21",
        )

    def redactar(self, instrucciones: str, contexto: dict) -> str:
        """Solicita al modelo una explicación sin darle herramientas.

        Parámetros:
            instrucciones: Texto que limita al modelo a explicar la decisión.
            contexto: Contexto estructurado que ya contiene el resultado determinista.

        Devuelve:
            Texto generado por Azure OpenAI.
        """

        respuesta = self.cliente.chat.completions.create(
            model=self.deployment,
            messages=[
                {"role": "system", "content": instrucciones},
                {"role": "user", "content": str(contexto)},
            ],
            temperature=0,
        )
        contenido = respuesta.choices[0].message.content
        return contenido or "No fue posible generar una explicación."


def crear_llm() -> ModeloLenguaje:
    """Crea el proveedor seleccionado por la variable LLM_PROVEEDOR.

    Devuelve:
        LLM falso por defecto o adaptador Azure si la variable vale "azure".

    Por qué existe:
        Permite cambiar el entorno sin tocar el flujo del agente.
    """

    proveedor = os.environ.get("LLM_PROVEEDOR", "falso").strip().lower()
    if proveedor == "azure":
        return LLMAzureOpenAI()
    return LLMFalso()
