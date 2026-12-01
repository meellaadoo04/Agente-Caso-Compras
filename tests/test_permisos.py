"""Pruebas de filtrado por unidad de negocio y permisos.

Los casos C6 comprueban que SQL y herramientas no exponen datos de otra unidad.
"""

from pathlib import Path

from agente.modelos import Empleado
from agente.repositorio import RepositorioSQLite
from agente.herramientas import Herramientas


def test_c6_usuario_unidad_b_no_ve_contratos_de_unidad_a(bd_temporal: Path) -> None:
    """Comprueba que UNIDAD_B no obtiene el contrato de UNIDAD_A."""

    repositorio = RepositorioSQLite(bd_temporal)
    empleado = Empleado("EMP-B1", "Bruno Inventado", "UNIDAD_B", "solicitante")
    herramientas = Herramientas(repositorio, empleado)

    contratos = herramientas.buscar_contratos("PROV-CONTRATO", "informatica")

    assert contratos == []


def test_usuario_no_ve_proveedores_de_otra_unidad(bd_temporal: Path) -> None:
    """Comprueba que el proveedor fijo de UNIDAD_A no se expande a UNIDAD_B."""

    repositorio = RepositorioSQLite(bd_temporal)

    proveedor = repositorio.buscar_proveedor("Proveedor Contrato Ficticio", "UNIDAD_B")

    assert proveedor is None
