"""Pruebas HTTP del endpoint de consulta FastAPI.

Validan una respuesta correcta y los códigos 422 y 404 definidos por el contrato.
"""

from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from agente.api import app


@pytest.fixture
def cliente_api(bd_temporal: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    """Prepara el TestClient con la base temporal y el proveedor falso."""

    monkeypatch.setenv("RUTA_BD", str(bd_temporal))
    monkeypatch.setenv("LLM_PROVEEDOR", "falso")
    return TestClient(app)


def test_respuesta_correcta(cliente_api: TestClient) -> None:
    """Comprueba una consulta válida y el formato básico de respuesta."""

    respuesta = cliente_api.post(
        "/consulta",
        json={
            "usuario_id": "EMP-A1",
            "proveedor": "PROV-NUEVO",
            "categoria": "informatica",
            "importe": 10000,
        },
    )

    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["decision"] in ("RUTA_MENOR", "RUTA_LICITADA", "BLOQUEADO", "REVISION_MANUAL")
    assert "pasos" in cuerpo


def test_422_importe_negativo(cliente_api: TestClient) -> None:
    """Comprueba que Pydantic rechaza importes menores o iguales a cero."""

    respuesta = cliente_api.post(
        "/consulta",
        json={
            "usuario_id": "EMP-A1",
            "proveedor": "PROV-NUEVO",
            "categoria": "informatica",
            "importe": -1,
        },
    )

    assert respuesta.status_code == 422


def test_422_campo_extra(cliente_api: TestClient) -> None:
    """Comprueba que se rechaza cualquier propiedad no definida en el contrato."""

    respuesta = cliente_api.post(
        "/consulta",
        json={
            "usuario_id": "EMP-A1",
            "proveedor": "PROV-NUEVO",
            "categoria": "informatica",
            "importe": 1000,
            "campo_extra": "no permitido",
        },
    )

    assert respuesta.status_code == 422


def test_404_usuario_inexistente(cliente_api: TestClient) -> None:
    """Comprueba que un empleado desconocido devuelve 404."""

    respuesta = cliente_api.post(
        "/consulta",
        json={
            "usuario_id": "NO-EXISTE",
            "proveedor": "PROV-NUEVO",
            "categoria": "informatica",
            "importe": 1000,
        },
    )

    assert respuesta.status_code == 404
