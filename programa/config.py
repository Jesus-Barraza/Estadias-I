# programa/configuracion.py

APP_VERSION = "0.9.1"

GITHUB_OWNER = "Jesus-Barraza"
GITHUB_REPO = "Estadias-I"

GITHUB_API = (
    f"https://api.github.com/repos/"
    f"{GITHUB_OWNER}/{GITHUB_REPO}/releases/latest"
)

INSTALLER_NAME = "Programa-de-Licencias_Setup.exe"

UPDATE_CHECK_INTERVAL = 6 * 60 * 60  # 6 horas