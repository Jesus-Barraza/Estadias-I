#Imports
from PySide6.QtCore import QSize
from PySide6.QtGui import QColor, QIcon, QPainter


def themed_icon(icon_path, dark_mode):
    icon = QIcon(str(icon_path))
    if not dark_mode:
        return icon

    pixmap = icon.pixmap(QSize(55, 55))
    if pixmap.isNull():
        raise RuntimeError(f"No se pudo cargar el icono: {icon_path}")

    painter = QPainter(pixmap)
    painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
    painter.fillRect(pixmap.rect(), QColor("#E8EDF5"))
    painter.end()
    return QIcon(pixmap)