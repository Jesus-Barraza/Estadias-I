from io import BytesIO
from pathlib import Path

from PIL import Image
from PySide6.QtCore import QBuffer, QIODevice, Qt
from PySide6.QtGui import QImage, QPainter
from PySide6.QtSvg import QSvgRenderer


RECURSOS = Path(__file__).resolve().parent
DIRECTORIO_SVG = RECURSOS / "svg"
ARCHIVO_SALIDA = RECURSOS / "project_icon.ico"
TAMANOS = (16, 24, 32, 48, 64, 128, 256)


def convertir_svg_a_imagen(archivo_svg, tamano):
    renderer = QSvgRenderer(str(archivo_svg))
    if not renderer.isValid():
        raise ValueError(f"El archivo SVG no es válido: {archivo_svg}")

    imagen_qt = QImage(tamano, tamano, QImage.Format.Format_RGBA8888)
    imagen_qt.fill(Qt.GlobalColor.transparent)
    painter = QPainter(imagen_qt)
    if not painter.isActive():
        raise RuntimeError(f"No se pudo preparar el lienzo de {tamano}x{tamano}")

    try:
        renderer.render(painter)
    finally:
        painter.end()

    buffer = QBuffer()
    if not buffer.open(QIODevice.OpenModeFlag.WriteOnly):
        raise RuntimeError("No se pudo preparar el buffer PNG")

    try:
        if not imagen_qt.save(buffer, "PNG"):
            raise RuntimeError(f"No se pudo rasterizar el SVG: {archivo_svg}")
        png = bytes(buffer.data())
    finally:
        buffer.close()

    with BytesIO(png) as contenido:
        return Image.open(contenido).convert("RGBA")


def generar_icono(archivo_salida=ARCHIVO_SALIDA):
    imagenes = []

    for tamano in TAMANOS:
        archivo_svg = DIRECTORIO_SVG / f"project_icon{tamano}x{tamano}.svg"
        if not archivo_svg.is_file():
            raise FileNotFoundError(f"No se encontró el icono SVG: {archivo_svg}")

        imagenes.append(convertir_svg_a_imagen(archivo_svg, tamano))

    imagenes[-1].save(
        archivo_salida,
        format="ICO",
        sizes=[(tamano, tamano) for tamano in TAMANOS],
        append_images=imagenes[:-1],
    )
    print(f"Icono ICO creado correctamente: {archivo_salida}")


if __name__ == "__main__":
    generar_icono()
