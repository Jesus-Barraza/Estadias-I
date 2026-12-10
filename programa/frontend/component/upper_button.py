from pathlib import Path

from PySide6.QtCore import QEvent, QEasingCurve, QSize, Qt, QVariantAnimation, QSettings
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QPushButton

def dark_mode_enabled():
    return QSettings().value("appearance/dark_mode", False, type=bool)

class HoverIconButton(QPushButton):
    def __init__(self, text: str, normal_icon: Path, highlighted_icon: Path, parent=None):
        super().__init__(text, parent)
        self._icon_size = QSize(55, 55)
        self._normal_pixmap = QIcon(str(normal_icon)).pixmap(self._icon_size)
        self._highlighted_pixmap = QIcon(str(highlighted_icon)).pixmap(self._icon_size)
        if self._normal_pixmap.isNull() or self._highlighted_pixmap.isNull():
            raise RuntimeError(
                f"No se pudieron cargar los iconos del botón: {normal_icon}, {highlighted_icon}"
            )

        self._icon_progress = 0.0
        self.setIconSize(self._icon_size)

        self._animation = QVariantAnimation(self)
        self._animation.setDuration(180)
        self._animation.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self._animation.valueChanged.connect(self._set_icon_progress)
        self._set_icon_progress(0.0)

    def _set_icon_progress(self, progress: float):
        self._icon_progress = float(progress)
        icon_pixmap = QPixmap(self._icon_size)
        icon_pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(icon_pixmap)
        painter.setOpacity(1.0 - self._icon_progress)
        painter.drawPixmap(0, 0, self._normal_pixmap)
        painter.setOpacity(self._icon_progress)
        painter.drawPixmap(0, 0, self._highlighted_pixmap)
        painter.end()

        icon = QIcon()
        icon.addPixmap(icon_pixmap, QIcon.Mode.Normal)
        icon.addPixmap(icon_pixmap, QIcon.Mode.Disabled)
        self.setIcon(icon)

    def _animate_icon(self, progress: float):
        self._animation.stop()
        self._animation.setStartValue(self._icon_progress)
        self._animation.setEndValue(progress)
        self._animation.start()

    def enterEvent(self, event):
        if self.isEnabled():
            self._animate_icon(1.0)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._animate_icon(0.0 if self.isEnabled() else 1.0)
        super().leaveEvent(event)

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() == QEvent.Type.EnabledChange:
            target = 1.0 if not self.isEnabled() or self.underMouse() else 0.0
            self._animate_icon(target)