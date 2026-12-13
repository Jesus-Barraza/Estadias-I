import os
import sqlite3

from .credential_store import (
    ACTIVE_KEY_TARGET,
    PENDING_KEY_TARGET,
    delete_key,
    read_key,
    store_key,
)
from .generadordb import generar_base_datos
from .paths import (
    DATABASE_DIR,
    DATABASE_PATH,
    LEGACY_DATABASES,
    LEGACY_PENDING_DATABASE_PATH,
    LEGACY_ROLLBACK_DATABASE_PATH,
    PENDING_DATABASE_PATH,
    ROLLBACK_DATABASE_PATH,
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


def _validate_database(database_path):
    connection = sqlite3.connect(str(database_path))
    try:
        integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
        if integrity != "ok":
            raise RuntimeError(f"La copia de base de datos no es válida: {integrity}")

        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        required_tables = {"users", "clients", "licenses_category", "licenses"}
        if not required_tables.issubset(tables):
            raise RuntimeError("La copia no contiene el esquema requerido.")
    finally:
        connection.close()


def _apply_pending_restore():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    for legacy_path, current_path in (
        (LEGACY_PENDING_DATABASE_PATH, PENDING_DATABASE_PATH),
        (LEGACY_ROLLBACK_DATABASE_PATH, ROLLBACK_DATABASE_PATH),
    ):
        if legacy_path.exists() and current_path.exists():
            raise RuntimeError(
                f"Hay archivos de restauración duplicados: {legacy_path} y {current_path}"
            )
        if legacy_path.exists():
            os.replace(legacy_path, current_path)

    pending_key = read_key(PENDING_KEY_TARGET)
    if pending_key is None:
        if PENDING_DATABASE_PATH.exists():
            PENDING_DATABASE_PATH.unlink()
        if ROLLBACK_DATABASE_PATH.exists():
            ROLLBACK_DATABASE_PATH.unlink()
        return

    if not PENDING_DATABASE_PATH.exists():
        if ROLLBACK_DATABASE_PATH.exists():
            if read_key(ACTIVE_KEY_TARGET) == pending_key:
                delete_key(PENDING_KEY_TARGET)
                ROLLBACK_DATABASE_PATH.unlink()
                return

            if DATABASE_PATH.exists():
                os.replace(DATABASE_PATH, PENDING_DATABASE_PATH)
            os.replace(ROLLBACK_DATABASE_PATH, DATABASE_PATH)
            raise RuntimeError(
                "Se interrumpió la restauración; se recuperó la base anterior. "
                "Vuelve a iniciar el programa para reintentar."
            )

        raise RuntimeError(
            "Hay una clave de restauración pendiente, pero falta su base de datos."
        )

    _validate_database(PENDING_DATABASE_PATH)
    if DATABASE_PATH.exists() and not ROLLBACK_DATABASE_PATH.exists():
        _copy_database(DATABASE_PATH, ROLLBACK_DATABASE_PATH)

    try:
        os.replace(PENDING_DATABASE_PATH, DATABASE_PATH)
        store_key(pending_key, ACTIVE_KEY_TARGET)
    except (OSError, RuntimeError) as error:
        if not PENDING_DATABASE_PATH.exists() and DATABASE_PATH.exists():
            os.replace(DATABASE_PATH, PENDING_DATABASE_PATH)
        if ROLLBACK_DATABASE_PATH.exists():
            os.replace(ROLLBACK_DATABASE_PATH, DATABASE_PATH)
        raise RuntimeError(
            "No se pudo completar la restauración; se conservó la copia pendiente."
        ) from error

    delete_key(PENDING_KEY_TARGET)
    if ROLLBACK_DATABASE_PATH.exists():
        ROLLBACK_DATABASE_PATH.unlink()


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


_apply_pending_restore()
_initialize_database(DATABASE_PATH, LEGACY_DATABASES)

conexion = sqlite3.connect(str(DATABASE_PATH))
conexion.execute("PRAGMA foreign_keys = ON")
cursor = conexion.cursor()
