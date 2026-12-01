"""Generador reproducible de datos ficticios en SQLite.

Crea tablas simples y carga empleados, proveedores, contratos, compras y
parámetros. La fecha y la semilla están fijadas para que las pruebas sean
predecibles y no dependan del reloj del sistema.
"""

from __future__ import annotations

import argparse
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path


FECHA_REFERENCIA = date(2026, 6, 1)
SEMILLA = 42
UMBRAL = 25000.0
VENTANA_DIAS = 60


def crear_tablas(conexion: sqlite3.Connection) -> None:
    """Crea las tablas necesarias si no existen.

    Parámetros:
        conexion: Conexión abierta a la base SQLite.

    Devuelve:
        None. Se crean las tablas en el esquema de la base.

    Por qué existe:
        La estructura queda centralizada y es fácil de leer desde el script.
    """

    conexion.executescript(
        """
        CREATE TABLE IF NOT EXISTS empleados (
            id TEXT PRIMARY KEY,
            nombre TEXT NOT NULL,
            unidad TEXT NOT NULL,
            rol TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS proveedores (
            id TEXT PRIMARY KEY,
            nombre TEXT NOT NULL,
            nif TEXT,
            categoria TEXT NOT NULL,
            unidad TEXT NOT NULL,
            en_lista_negra INTEGER NOT NULL
        );

        CREATE TABLE IF NOT EXISTS contratos (
            id TEXT PRIMARY KEY,
            proveedor_id TEXT NOT NULL,
            unidad TEXT NOT NULL,
            categoria TEXT NOT NULL,
            fecha_inicio TEXT NOT NULL,
            fecha_fin TEXT NOT NULL,
            estado TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS compras (
            id TEXT PRIMARY KEY,
            empleado_id TEXT NOT NULL,
            proveedor_id TEXT NOT NULL,
            categoria TEXT NOT NULL,
            unidad TEXT NOT NULL,
            importe REAL NOT NULL,
            fecha TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS parametros (
            unidad TEXT NOT NULL,
            categoria TEXT NOT NULL,
            umbral REAL NOT NULL,
            ventana_dias INTEGER NOT NULL,
            PRIMARY KEY (unidad, categoria)
        );
        """
    )


def limpiar_tablas(conexion: sqlite3.Connection) -> None:
    """Vacía todas las tablas para que una ejecución sea determinista.

    Parámetros:
        conexion: Conexión abierta a la base SQLite.

    Devuelve:
        None. Las tablas quedan vacías y listas para insertar datos nuevos.

    Por qué existe:
        Evita duplicados y hace que regenerar la base tenga siempre el mismo estado.
    """

    for nombre in ("compras", "contratos", "proveedores", "empleados", "parametros"):
        conexion.execute(f"DELETE FROM {nombre}")


def insertar_registros_fijos(conexion: sqlite3.Connection) -> None:
    """Inserta empleados y proveedores necesarios para los casos dorados.

    Parámetros:
        conexion: Conexión abierta a la base SQLite.

    Devuelve:
        None. Guarda los registros fijos dentro de las tablas.

    Por qué existe:
        Los identificadores legibles permiten defender y reproducir C1-C10.
    """

    conexion.executemany(
        "INSERT INTO empleados (id, nombre, unidad, rol) VALUES (?, ?, ?, ?)",
        [
            ("EMP-A1", "Ada Inventada", "UNIDAD_A", "solicitante"),
            ("EMP-B1", "Bruno Inventado", "UNIDAD_B", "solicitante"),
        ],
    )

    proveedores = [
        ("PROV-CONTRATO", "Proveedor Contrato Ficticio", "FICT000001", "informatica", "UNIDAD_A", 0),
        ("PROV-NUEVO", "Proveedor Nuevo Ficticio", "FICT000002", "informatica", "UNIDAD_A", 0),
        ("PROV-BLOQUEADO", "Proveedor Bloqueado Ficticio", "FICT000003", "informatica", "UNIDAD_A", 1),
        ("PROV-FRACC-40", "Proveedor Fraccion 40 Ficticio", "FICT000004", "informatica", "UNIDAD_A", 0),
        ("PROV-FRACC-75", "Proveedor Fraccion 75 Ficticio", "FICT000005", "informatica", "UNIDAD_A", 0),
        ("PROV-SIN-NIF", "Proveedor Sin Nif Ficticio", None, "informatica", "UNIDAD_A", 0),
    ]
    conexion.executemany(
        "INSERT INTO proveedores (id, nombre, nif, categoria, unidad, en_lista_negra) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        proveedores,
    )

    conexion.execute(
        "INSERT INTO contratos (id, proveedor_id, unidad, categoria, fecha_inicio, fecha_fin, estado) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            "C1",
            "PROV-CONTRATO",
            "UNIDAD_A",
            "informatica",
            "2026-01-01",
            "2026-12-31",
            "VIGENTE",
        ),
    )

    conexion.execute(
        "INSERT INTO compras (id, empleado_id, proveedor_id, categoria, unidad, importe, fecha) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        ("COMP-FRACC-40", "EMP-A1", "PROV-FRACC-40", "informatica", "UNIDAD_A", 20000.0,
         (FECHA_REFERENCIA - timedelta(days=40)).isoformat()),
    )
    conexion.execute(
        "INSERT INTO compras (id, empleado_id, proveedor_id, categoria, unidad, importe, fecha) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        ("COMP-FRACC-75", "EMP-A1", "PROV-FRACC-75", "informatica", "UNIDAD_A", 20000.0,
         (FECHA_REFERENCIA - timedelta(days=75)).isoformat()),
    )


def insertar_parametros(conexion: sqlite3.Connection) -> None:
    """Inserta el umbral y la ventana para todas las unidades y categorías.

    Parámetros:
        conexion: Conexión abierta a la base SQLite.

    Devuelve:
        None. Guarda los parámetros compartidos en la tabla correspondiente.
    """

    categorias = ("informatica", "oficina", "viajes")
    filas = [
        (unidad, categoria, UMBRAL, VENTANA_DIAS)
        for unidad in ("UNIDAD_A", "UNIDAD_B")
        for categoria in categorias
    ]
    conexion.executemany(
        "INSERT INTO parametros (unidad, categoria, umbral, ventana_dias) "
        "VALUES (?, ?, ?, ?)",
        filas,
    )


def insertar_datos_relleno(conexion: sqlite3.Connection) -> None:
    """Añade datos ficticios aleatorios sin modificar proveedores fijos.

    Parámetros:
        conexion: Conexión abierta a la base SQLite.

    Devuelve:
        None. Inserta unos 20 proveedores, 10 contratos y 100 compras.

    Por qué existe:
        La tabla parece realista sin introducir datos personales o información auténtica.
    """

    generador = random.Random(SEMILLA)
    categorias = ("informatica", "oficina", "viajes")

    proveedores_relleno: list[tuple[str, str, str, str, str, int]] = []
    for indice in range(1, 21):
        unidad = "UNIDAD_A" if indice % 2 else "UNIDAD_B"
        categoria = categorias[indice % len(categorias)]
        proveedores_relleno.append(
            (
                f"PROV-R{indice:02d}",
                f"Proveedor Ficticio {indice}",
                f"R{indice:06d}",
                categoria,
                unidad,
                0,
            )
        )

    conexion.executemany(
        "INSERT INTO proveedores (id, nombre, nif, categoria, unidad, en_lista_negra) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        proveedores_relleno,
    )

    contratos_relleno: list[tuple[str, str, str, str, str, str, str]] = []
    for indice in range(1, 11):
        proveedor = proveedores_relleno[indice - 1]
        contratos_relleno.append(
            (
                f"CONTR-R{indice:02d}",
                proveedor[0],
                proveedor[4],
                proveedor[3],
                "2026-01-01",
                "2026-12-31",
                "VIGENTE",
            )
        )

    conexion.executemany(
        "INSERT INTO contratos (id, proveedor_id, unidad, categoria, fecha_inicio, fecha_fin, estado) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        contratos_relleno,
    )

    empleados = ("EMP-A1", "EMP-B1")
    compras_relleno: list[tuple[str, str, str, str, str, float, str]] = []
    for indice in range(1, 101):
        proveedor = generador.choice(proveedores_relleno)
        empleado = "EMP-A1" if proveedor[4] == "UNIDAD_A" else "EMP-B1"
        dias_atras = generador.randint(1, 180)
        compras_relleno.append(
            (
                f"COMP-R{indice:03d}",
                empleado,
                proveedor[0],
                proveedor[3],
                proveedor[4],
                round(generador.uniform(100.0, 12000.0), 2),
                (FECHA_REFERENCIA - timedelta(days=dias_atras)).isoformat(),
            )
        )

    conexion.executemany(
        "INSERT INTO compras (id, empleado_id, proveedor_id, categoria, unidad, importe, fecha) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        compras_relleno,
    )


def generar_bd(ruta_bd: str | Path) -> None:
    """Genera una base SQLite limpia en la ruta indicada.

    Parámetros:
        ruta_bd: Ruta del archivo SQLite que se debe crear.

    Devuelve:
        None. Crea el archivo y confirma las inserciones.

    Por qué existe:
        Permite usar la misma generación en el arranque, en tests y en Docker.
    """

    ruta = Path(ruta_bd)
    ruta.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(ruta) as conexion:
        crear_tablas(conexion)
        limpiar_tablas(conexion)
        insertar_registros_fijos(conexion)
        insertar_parametros(conexion)
        insertar_datos_relleno(conexion)
        conexion.commit()


def main() -> None:
    """Procesa el argumento opcional y genera la base de datos.

    Parámetros:
        No recibe parámetros directamente: usa argparse.

    Devuelve:
        None. Registra el resultado mediante un mensaje de consola.
    """

    raiz = Path(__file__).resolve().parents[2]
    ruta_por_defecto = raiz / "data" / "compras.db"

    parser = argparse.ArgumentParser(description="Genera datos ficticios SQLite")
    parser.add_argument("ruta_bd", nargs="?", default=str(ruta_por_defecto))
    argumentos = parser.parse_args()

    generar_bd(argumentos.ruta_bd)
    print(f"Base generada en {argumentos.ruta_bd}")


if __name__ == "__main__":
    main()
