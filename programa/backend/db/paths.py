import os
from pathlib import Path


ROAMING_APPDATA_DIR = Path(
    os.environ.get("APPDATA")
    or (Path.home() / "AppData" / "Roaming")
)

APPDATA_DIR = ROAMING_APPDATA_DIR / "ProgramaLicencias"
DATABASE_DIR = APPDATA_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "licencias.db"

PROJECT_DIR = Path(__file__).resolve().parents[3]
PROGRAM_DIR = Path(__file__).resolve().parents[2]
LEGACY_APPDATA_DIR = ROAMING_APPDATA_DIR / "Programa-de-licencias"
LEGACY_DATABASES = (
    LEGACY_APPDATA_DIR / "licencias.db",
    PROJECT_DIR / "licencias.db",
    PROGRAM_DIR / "licencias.db",
)

PENDING_DATABASE_PATH = DATABASE_DIR / "restore_pending.db"
ROLLBACK_DATABASE_PATH = DATABASE_DIR / "restore_rollback.db"
LEGACY_PENDING_DATABASE_PATH = LEGACY_APPDATA_DIR / "restore_pending.db"
LEGACY_ROLLBACK_DATABASE_PATH = LEGACY_APPDATA_DIR / "restore_rollback.db"
