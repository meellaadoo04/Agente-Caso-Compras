"""Acceso a datos y adaptación entre el dominio y SQLite.

El protocolo permite cambiar SQLite por otra fuente sin cambiar al agente.
Todas las búsquedas sensibles reciben la unidad de forma obligatoria.
"""

from datetime import date
import sqlite3
from pathlib import Path
from typing import Protocol

from agente.modelos import Compra, Contrato, Empleado, Parametro, Proveedor


class Repositorio(Protocol):
    """Contrato mínimo que debe implementar cualquier fuente de datos.

    Si se cambiara a Databricks, bastaría otra clase que implemente estos
    métodos con las mismas firmas; el agente no conocería el proveedor SQL.
    """

    def cargar_empleado(self, empleado_id: str) -> Empleado | None:
        """Carga un empleado por identificador sin aplicar filtros de unidad."""
        ...

    def buscar_proveedor(self, nombre_o_nif: str, unidad: str) -> Proveedor | None:
        """Busca un proveedor por nombre o NIF dentro de una unidad."""
        ...

    def buscar_proveedor_por_id(self, proveedor_id: str, unidad: str) -> Proveedor | None:
        """Busca un proveedor por ID dentro de una unidad obligatoria."""
        ...

    def buscar_contratos(
        self,
        proveedor_id: str,
        categoria: str,
        unidad: str,
    ) -> list[Contrato]:
        """Busca contratos compatibles dentro de una unidad obligatoria."""
        ...

    def buscar_compras(
        self,
        proveedor_id: str,
        categoria: str,
        unidad: str,
    ) -> list[Compra]:
        """Busca compras previas del proveedor y categoría dentro de una unidad."""
        ...

    def buscar_parametro(self, unidad: str, categoria: str) -> Parametro | None:
        """Busca el umbral y la ventana para unidad y categoría."""
        ...


class RepositorioSQLite:
    """Adaptador SQLite del protocolo de repositorio.

    Usa parámetros ``?`` en todas las consultas. El filtro de unidad aparece
    explícitamente en las consultas sensibles para limitar el acceso en código.
    """

    def __init__(self, ruta_bd: str | Path) -> None:
        """Guarda la ruta SQLite y mantiene la implementación sencilla.

        Parámetros:
            ruta_bd: Archivo SQLite que contiene las tablas del dominio.

        Por qué existe:
            Centraliza la configuración para que todos los métodos abran una conexión.
        """

        self.ruta_bd = str(ruta_bd)

    def cargar_empleado(self, empleado_id: str) -> Empleado | None:
        """Carga un empleado por ID; su unidad forma parte del resultado."""

        with sqlite3.connect(self.ruta_bd) as conexion:
            fila = conexion.execute(
                "SELECT id, nombre, unidad, rol FROM empleados WHERE id = ?",
                (empleado_id,),
            ).fetchone()
        if fila is None:
            return None
        return Empleado(id=fila[0], nombre=fila[1], unidad=fila[2], rol=fila[3])

    def buscar_proveedor(self, nombre_o_nif: str, unidad: str) -> Proveedor | None:
        """Busca por coincidencia exacta de nombre o NIF dentro de una unidad."""

        with sqlite3.connect(self.ruta_bd) as conexion:
            fila = conexion.execute(
                """
                SELECT id, nombre, nif, categoria, unidad, en_lista_negra
                FROM proveedores
                WHERE unidad = ? AND (id = ? OR nombre = ? OR nif = ?)
                """,
                (unidad, nombre_o_nif, nombre_o_nif, nombre_o_nif),
            ).fetchone()
        if fila is None:
            return None
        return Proveedor(
            id=fila[0],
            nombre=fila[1],
            nif=fila[2],
            categoria=fila[3],
            unidad=fila[4],
            en_lista_negra=bool(fila[5]),
        )

    def buscar_proveedor_por_id(self, proveedor_id: str, unidad: str) -> Proveedor | None:
        """Busca por identificador solo dentro de la unidad indicada."""

        with sqlite3.connect(self.ruta_bd) as conexion:
            fila = conexion.execute(
                """
                SELECT id, nombre, nif, categoria, unidad, en_lista_negra
                FROM proveedores
                WHERE id = ? AND unidad = ?
                """,
                (proveedor_id, unidad),
            ).fetchone()
        if fila is None:
            return None
        return Proveedor(
            id=fila[0],
            nombre=fila[1],
            nif=fila[2],
            categoria=fila[3],
            unidad=fila[4],
            en_lista_negra=bool(fila[5]),
        )

    def buscar_contratos(
        self,
        proveedor_id: str,
        categoria: str,
        unidad: str,
    ) -> list[Contrato]:
        """Busca contratos filtrando siempre por proveedor, categoría y unidad."""

        with sqlite3.connect(self.ruta_bd) as conexion:
            filas = conexion.execute(
                """
                SELECT id, proveedor_id, unidad, categoria, fecha_inicio, fecha_fin, estado
                FROM contratos
                WHERE proveedor_id = ? AND categoria = ? AND unidad = ?
                """,
                (proveedor_id, categoria, unidad),
            ).fetchall()

        return [
            Contrato(
                id=fila[0],
                proveedor_id=fila[1],
                unidad=fila[2],
                categoria=fila[3],
                fecha_inicio=date.fromisoformat(fila[4]),
                fecha_fin=date.fromisoformat(fila[5]),
                estado=fila[6],
            )
            for fila in filas
        ]

    def buscar_compras(
        self,
        proveedor_id: str,
        categoria: str,
        unidad: str,
    ) -> list[Compra]:
        """Busca compras previas de la combinación proveedor-categoría-unidad."""

        with sqlite3.connect(self.ruta_bd) as conexion:
            filas = conexion.execute(
                """
                SELECT id, empleado_id, proveedor_id, categoria, unidad, importe, fecha
                FROM compras
                WHERE proveedor_id = ? AND categoria = ? AND unidad = ?
                """,
                (proveedor_id, categoria, unidad),
            ).fetchall()

        return [
            Compra(
                id=fila[0],
                empleado_id=fila[1],
                proveedor_id=fila[2],
                categoria=fila[3],
                unidad=fila[4],
                importe=float(fila[5]),
                fecha=date.fromisoformat(fila[6]),
            )
            for fila in filas
        ]

    def buscar_parametro(self, unidad: str, categoria: str) -> Parametro | None:
        """Busca los parámetros aplicables dentro de una unidad y categoría."""

        with sqlite3.connect(self.ruta_bd) as conexion:
            fila = conexion.execute(
                """
                SELECT unidad, categoria, umbral, ventana_dias
                FROM parametros
                WHERE unidad = ? AND categoria = ?
                """,
                (unidad, categoria),
            ).fetchone()
        if fila is None:
            return None
        return Parametro(
            unidad=fila[0],
            categoria=fila[1],
            umbral=float(fila[2]),
            ventana_dias=int(fila[3]),
        )
