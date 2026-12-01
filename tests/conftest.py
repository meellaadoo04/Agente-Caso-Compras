"""Fixtures compartidos de pytest.

Crea una base SQLite temporal para que las pruebas futuras no dependan de
un archivo local ni compartan estado entre ejecuciones.
"""

from pathlib import Path

import pytest

from data.seed.generate_data import generar_bd


@pytest.fixture
def bd_temporal(tmp_path: Path) -> Path:
    """Genera una base SQLite aislada dentro del directorio temporal de pytest.

    Parámetros:
        tmp_path: Carpeta temporal proporcionada por pytest.

    Devuelve:
        Path con la ruta del archivo SQLite generado.

    Por qué existe:
        Permite que cada prueba use datos reproducibles sin modificar la base real.
    """

    ruta_bd = tmp_path / "compras.db"
    generar_bd(ruta_bd)
    return ruta_bd
