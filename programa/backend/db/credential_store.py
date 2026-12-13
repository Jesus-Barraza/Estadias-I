import sqlite3
from pathlib import Path

import pywintypes
import win32cred
import winerror
from cryptography.fernet import Fernet


ACTIVE_KEY_TARGET = "Programa-de-Licencias:FernetKey"
PENDING_KEY_TARGET = "Programa-de-Licencias:PendingFernetKey"


def read_key(target=ACTIVE_KEY_TARGET):
    try:
        credential = win32cred.CredRead(
            target,
            win32cred.CRED_TYPE_GENERIC,
        )
    except pywintypes.error as error:
        if error.winerror == winerror.ERROR_NOT_FOUND:
            return None
        raise RuntimeError("No se pudo leer la clave del Administrador de credenciales.") from error

    credential_blob = credential["CredentialBlob"]
    key = (
        credential_blob.decode("utf-16-le").encode("ascii")
        if isinstance(credential_blob, bytes)
        else credential_blob.encode("ascii")
    )
    Fernet(key)
    return key


def store_key(key, target=ACTIVE_KEY_TARGET):
    Fernet(key)
    try:
        win32cred.CredWrite(
            {
                "Type": win32cred.CRED_TYPE_GENERIC,
                "TargetName": target,
                "UserName": "Programa-de-Licencias",
                "CredentialBlob": key.decode("ascii"),
                "Persist": win32cred.CRED_PERSIST_LOCAL_MACHINE,
            },
            0,
        )
    except pywintypes.error as error:
        raise RuntimeError(
            "No se pudo guardar la clave en el Administrador de credenciales."
        ) from error


def delete_key(target):
    try:
        win32cred.CredDelete(target, win32cred.CRED_TYPE_GENERIC, 0)
    except pywintypes.error as error:
        if error.winerror != winerror.ERROR_NOT_FOUND:
            raise RuntimeError(
                "No se pudo eliminar la clave temporal del Administrador de credenciales."
            ) from error


def _database_has_licenses(database_path):
    database_path = Path(database_path)
    if not database_path.is_file():
        return False

    connection = sqlite3.connect(str(database_path))
    try:
        return connection.execute(
            "SELECT EXISTS(SELECT 1 FROM licenses)"
        ).fetchone()[0]
    finally:
        connection.close()


def load_or_create_key(database_path, legacy_key_paths):
    key = read_key()
    if key is not None:
        return key

    key = next(
        (Path(path).read_bytes() for path in legacy_key_paths if Path(path).is_file()),
        None,
    )
    if key is None:
        if _database_has_licenses(database_path):
            raise RuntimeError(
                "Hay licencias guardadas, pero no se encontró la clave anterior. "
                "Copia secret.key junto al ejecutable y vuelve a iniciar el programa."
            )
        key = Fernet.generate_key()

    Fernet(key)
    store_key(key)
    return key
