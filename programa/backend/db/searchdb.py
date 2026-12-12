import os
import sqlite3
from pathlib import Path

from .generadordb import generar_base_datos


APPDATA_DIR = Path(
    os.environ.get("APPDATA")
    or (Path.home() / "AppData" / "Roaming")
) / "Programa-de-licencias"
DATABASE_PATH = APPDATA_DIR / "licencias.db"

PROJECT_DIR = Path(__file__).resolve().parents[3]
PROGRAM_DIR = Path(__file__).resolve().parents[2]
LEGACY_DATABASES = (
    PROJECT_DIR / "licencias.db",
    PROGRAM_DIR / "licencias.db",
)


def _copy_database(source_path, destination_path):
    source_connection = sqlite3.connect(str(source_path))
    try:
        destination_connection = sqlite3.connect(str(destination_path))
        try:
            source_connection.backup(destination_connection)
        finally:
            destination_connection.close()
    finally:
        source_connection.close()


def _initialize_database(database_path, legacy_databases):
    database_path.parent.mkdir(parents=True, exist_ok=True)
    if database_path.exists():
        return

    legacy_database = next(
        (path for path in legacy_databases if path.is_file()),
        None,
    )
    if legacy_database is not None:
        _copy_database(legacy_database, database_path)
    else:
        generar_base_datos(database_path)


_initialize_database(DATABASE_PATH, LEGACY_DATABASES)

conexion = sqlite3.connect(str(DATABASE_PATH))
conexion.execute("PRAGMA foreign_keys = ON")
cursor = conexion.cursor()
