import base64
from io import BytesIO
import json
import os
import sqlite3
import tempfile
import zipfile
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from .credential_store import (
    ACTIVE_KEY_TARGET,
    PENDING_KEY_TARGET,
    delete_key,
    read_key,
    store_key,
)
from .paths import (
    DATABASE_DIR,
    DATABASE_PATH,
    PENDING_DATABASE_PATH,
)


_BACKUP_MAGIC = b"PCZONE-LICBACKUP"
_BACKUP_VERSION = 1
_SALT_LENGTH = 16
_KDF_ITERATIONS = 600_000
_MIN_PASSWORD_LENGTH = 12
_ARCHIVE_FILES = {"database.sqlite", "fernet.key", "manifest.json"}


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


def _derive_backup_key(password, salt):
    if not isinstance(password, str) or len(password) < _MIN_PASSWORD_LENGTH:
        raise ValueError("La contraseña de la copia debe tener al menos 12 caracteres.")

    derived_key = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=_KDF_ITERATIONS,
    ).derive(password.encode("utf-8"))
    return base64.urlsafe_b64encode(derived_key)


def _encrypt_backup(payload, password):
    salt = os.urandom(_SALT_LENGTH)
    token = Fernet(_derive_backup_key(password, salt)).encrypt(payload)
    return _BACKUP_MAGIC + bytes([_BACKUP_VERSION]) + salt + token


def _decrypt_backup(backup_data, password):
    header_length = len(_BACKUP_MAGIC) + 1 + _SALT_LENGTH
    if len(backup_data) <= header_length or not backup_data.startswith(_BACKUP_MAGIC):
        raise ValueError("El archivo no es una copia válida del programa.")

    version = backup_data[len(_BACKUP_MAGIC)]
    if version != _BACKUP_VERSION:
        raise ValueError("La versión de la copia no es compatible.")

    salt_start = len(_BACKUP_MAGIC) + 1
    salt = backup_data[salt_start:header_length]
    token = backup_data[header_length:]
    try:
        return Fernet(_derive_backup_key(password, salt)).decrypt(token)
    except InvalidToken as error:
        raise ValueError("Contraseña incorrecta o copia dañada.") from error


def _build_archive(database_data, encryption_key):
    archive_buffer = BytesIO()
    with zipfile.ZipFile(archive_buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(
            "manifest.json",
            json.dumps(
                {"format": "pczone-licbackup", "version": _BACKUP_VERSION}
            ),
        )
        archive.writestr("database.sqlite", database_data)
        archive.writestr("fernet.key", encryption_key)
    return archive_buffer.getvalue()


def _unpack_archive(archive_data):
    try:
        with zipfile.ZipFile(BytesIO(archive_data)) as archive:
            names = archive.namelist()
            if len(names) != len(_ARCHIVE_FILES) or set(names) != _ARCHIVE_FILES:
                raise ValueError("La copia no contiene los archivos esperados.")

            manifest = json.loads(archive.read("manifest.json").decode("utf-8"))
            if (
                not isinstance(manifest, dict)
                or manifest.get("format") != "pczone-licbackup"
                or manifest.get("version") != _BACKUP_VERSION
            ):
                raise ValueError("La versión de la copia no es compatible.")

            database_data = archive.read("database.sqlite")
            encryption_key = archive.read("fernet.key")
    except (zipfile.BadZipFile, KeyError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError("El contenido de la copia es inválido.") from error

    Fernet(encryption_key)
    return database_data, encryption_key


def _validate_database(database_path, encryption_key):
    connection = sqlite3.connect(str(database_path))
    try:
        integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
        if integrity != "ok":
            raise ValueError(f"La base de datos de la copia está dañada: {integrity}")

        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        required_tables = {"users", "clients", "licenses_category", "licenses"}
        if not required_tables.issubset(tables):
            raise ValueError("La copia no contiene el esquema requerido.")

        row = connection.execute(
            "SELECT lic_pass, key FROM licenses LIMIT 1"
        ).fetchone()
        if row is not None:
            cipher = Fernet(encryption_key)
            for value in row:
                if value is not None:
                    token = value if isinstance(value, bytes) else str(value).encode()
                    try:
                        cipher.decrypt(token)
                    except InvalidToken as error:
                        raise ValueError(
                            "La clave de cifrado no corresponde a esta base de datos."
                        ) from error
    finally:
        connection.close()


def copiar_base_datos(destination_path, password):
    if not DATABASE_PATH.is_file():
        raise FileNotFoundError(
            f"No se encontró la base de datos de origen: {DATABASE_PATH}"
        )

    encryption_key = read_key(ACTIVE_KEY_TARGET)
    if encryption_key is None:
        raise RuntimeError("No se encontró la clave de cifrado de esta instalación.")

    destination_path = Path(destination_path)
    if destination_path.resolve() == DATABASE_PATH.resolve():
        raise ValueError("El destino no puede reemplazar la base de datos activa.")

    with tempfile.TemporaryDirectory() as temporary_directory:
        snapshot_path = Path(temporary_directory) / "database.sqlite"
        _copy_database(DATABASE_PATH, snapshot_path)
        _validate_database(snapshot_path, encryption_key)
        archive_data = _build_archive(snapshot_path.read_bytes(), encryption_key)

    encrypted_backup = _encrypt_backup(archive_data, password)
    destination_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=destination_path.parent,
            prefix=f".{destination_path.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            temporary_file.write(encrypted_backup)
        os.replace(temporary_path, destination_path)
    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()


def restaurar_base_datos(backup_path, password):
    backup_path = Path(backup_path)
    if not backup_path.is_file():
        raise FileNotFoundError(f"No se encontró el archivo de copia: {backup_path}")
    if PENDING_DATABASE_PATH.exists() or read_key(PENDING_KEY_TARGET) is not None:
        raise RuntimeError(
            "Ya hay una restauración pendiente. Reinicia el programa antes de continuar."
        )

    archive_data = _decrypt_backup(backup_path.read_bytes(), password)
    database_data, encryption_key = _unpack_archive(archive_data)
    Fernet(encryption_key)

    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    pending_path = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=DATABASE_DIR,
            prefix=".restore-",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            pending_path = Path(temporary_file.name)
            temporary_file.write(database_data)

        _validate_database(pending_path, encryption_key)
        os.replace(pending_path, PENDING_DATABASE_PATH)
        try:
            store_key(encryption_key, PENDING_KEY_TARGET)
        except RuntimeError:
            PENDING_DATABASE_PATH.unlink(missing_ok=True)
            delete_key(PENDING_KEY_TARGET)
            raise
    finally:
        if pending_path is not None and pending_path.exists():
            pending_path.unlink()

