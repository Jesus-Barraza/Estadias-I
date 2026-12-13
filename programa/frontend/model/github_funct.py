
import hashlib
import os
import re
import tempfile
import requests

from pathlib import Path
from urllib.parse import urlparse
from packaging.version import Version, InvalidVersion

from config import (
    APP_VERSION,
    GITHUB_API,
    INSTALLER_NAME
)


class Actualizador:

    def __init__(self):
        self.version_actual = Version(APP_VERSION)
        self.release = None

    def comprobar_actualizacion(self):
        """
        Consulta el último GitHub Release.
        Devuelve los datos si existe una versión nueva.
        """
        self.release = None

        try:
            respuesta = requests.get(
                GITHUB_API,
                headers={
                    "Accept": "application/vnd.github+json",
                    "X-GitHub-Api-Version": "2022-11-28",
                    "User-Agent": "Programa-de-Licencias",
                },
                timeout=(5, 15),
            )

            #Si no encuentra nada
            if respuesta.status_code == 404:
                self.release = None
                return None

            respuesta.raise_for_status()

            #Datos del programa
            datos = respuesta.json()
            if not isinstance(datos, dict):
                raise ValueError("La respuesta de GitHub no tiene el formato esperado.")

            version_remota = Version(datos["tag_name"])

            if version_remota <= self.version_actual:
                return None

            assets = datos.get("assets", [])

            instalador = next(
                (
                    asset for asset in assets
                    if isinstance(asset, dict) and asset.get("name") == INSTALLER_NAME
                ),
                None
            )

            if instalador is None:
                raise ValueError(
                    "El Release no contiene el instalador esperado."
                )

            self.release = {
                "version": str(version_remota),
                "nombre": datos.get("name"),
                "descripcion": datos.get("body") or "Sin descripción.",
                "url_release": datos.get("html_url"),
                "instalador": instalador
            }

            return self.release

        except requests.RequestException as error:
            raise RuntimeError(
                f"No se pudo conectar con GitHub: {error}"
            ) from error

        except (KeyError, ValueError, InvalidVersion) as error:
            raise RuntimeError(
                f"El Release contiene información inválida: {error}"
            ) from error

    def descargar_actualizacion(self, carpeta_destino):
        """
        Descarga el instalador y verifica su SHA-256.
        No ejecuta el instalador automáticamente.
        """

        if not self.release:
            raise RuntimeError(
                "Primero debes comprobar si existe una actualización."
            )

        asset = self.release["instalador"]

        url = asset.get("browser_download_url")
        digest = asset.get("digest")
        expected_size = asset.get("size")

        if not url:
            raise RuntimeError(
                "El Release no contiene un enlace de descarga."
            )

        # Verificar el dominio inicial del enlace.
        parsed_url = urlparse(url)

        if parsed_url.scheme != "https" or parsed_url.hostname != "github.com":
            raise RuntimeError(
                "El enlace de descarga no es de un dominio permitido."
            )

        # No descargar si GitHub no proporciona el SHA-256.
        if not digest or not digest.startswith("sha256:"):
            raise RuntimeError(
                "El Release no proporciona un SHA-256 verificable."
            )

        if expected_size is not None and (
            not isinstance(expected_size, int) or expected_size < 0
        ):
            raise RuntimeError("El tamaño del instalador publicado no es válido.")

        sha256_esperado = digest.removeprefix("sha256:")

        if not re.fullmatch(r"[a-fA-F0-9]{64}", sha256_esperado):
            raise RuntimeError("El SHA-256 publicado no es válido.")

        carpeta = Path(carpeta_destino)
        carpeta.mkdir(parents=True, exist_ok=True)

        destino = carpeta / INSTALLER_NAME
        temporal = None
        sha256 = hashlib.sha256()
        bytes_descargados = 0

        try:
            with requests.get(
                url,
                stream=True,
                timeout=(10, 60),
                allow_redirects=True,
            ) as respuesta:

                respuesta.raise_for_status()
                final_url = urlparse(respuesta.url)
                if (
                    final_url.scheme != "https"
                    or final_url.hostname
                    not in {"github.com", "release-assets.githubusercontent.com"}
                ):
                    raise RuntimeError(
                        "La descarga fue redirigida a un dominio no permitido."
                    )

                with tempfile.NamedTemporaryFile(
                    mode="wb",
                    dir=carpeta,
                    prefix=f".{INSTALLER_NAME}.",
                    suffix=".part",
                    delete=False,
                ) as archivo:
                    temporal = Path(archivo.name)

                    for bloque in respuesta.iter_content(
                        chunk_size=1024 * 1024
                    ):
                        if bloque:
                            archivo.write(bloque)
                            sha256.update(bloque)
                            bytes_descargados += len(bloque)

            sha256_calculado = sha256.hexdigest()

            if sha256_calculado.lower() != sha256_esperado.lower():
                raise RuntimeError(
                    "La verificación SHA-256 ha fallado."
                )

            if expected_size is not None and bytes_descargados != expected_size:
                raise RuntimeError(
                    "El tamaño del instalador descargado no coincide con el publicado."
                )

            # Solo se publica el archivo final después de verificarlo.
            os.replace(temporal, destino)

            return destino

        finally:
            if temporal is not None:
                temporal.unlink(missing_ok=True)
