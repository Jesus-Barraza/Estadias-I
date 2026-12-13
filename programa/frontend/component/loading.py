#Importaciones
from PySide6.QtCore import QSettings, QEvent, QSize, Qt, QPointF, QTimer
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QFrame
)
from PySide6.QtGui import QColor, QPainter
from pathlib import Path

#Función para determinar el modo oscuro
def dark_mode_enabled():
    return QSettings().value("appearance/dark_mode", False, type=bool)

def apply_theme(enabled):
    style_name = "loading_dark.qss" if enabled else "loading.qss"
    return Path(__file__).resolve().parent.parent / "style" / style_name

from math import cos, sin, pi

from PySide6.QtCore import QPointF, QTimer
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QWidget

#El componente de la pantalla de carga
class LoadingSpinner(QWidget):
    #Inicializador
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(72, 72)
        self.phase = 0

        #Timer en general
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.next_frame)
        self.timer.start(80)

    #La carga del siguiente frame
    def next_frame(self):
        self.phase = (self.phase + 1) % 8
        self.update()

    #Función de pintado
    def paintEvent(self, event):
        #El pintado
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        #El centro de la figura
        center = QPointF(self.width() / 2, self.height() / 2)
        radius = 25

        #El ciclo
        for i in range(8):
            #Posición de todos los puntos (no es joda si requieres eso)
            angle = 2 * pi * i / 8 - pi / 2
            x = center.x() + radius * cos(angle)
            y = center.y() + radius * sin(angle)

            #Cada uno de los puntos
            age = (self.phase - i) % 8
            alpha = 255 - age * 26

            #Colocación de todos los puntos
            painter.setBrush(QColor(30, 120, 210, alpha))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(QPointF(x, y), 4, 4)

class LoadingScreen(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.setObjectName("subscreenOverlay")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)

        stylesheet_path = apply_theme(dark_mode_enabled())
        self.setStyleSheet(stylesheet_path.read_text(encoding="utf-8"))

        self.overlay_layout = QVBoxLayout(self)
        self.overlay_layout.setContentsMargins(0, 0, 0, 0)
        self.overlay_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        parent.installEventFilter(self)

    def eventFilter(self, watched, event):
        if watched is self.parentWidget() and event.type() == QEvent.Type.Resize:
            self.setGeometry(watched.rect())
        return super().eventFilter(watched, event)

    def add_panel(self, panel):
        panel.setMinimumSize(QSize(100, 100))
        panel.setMaximumSize(QSize(150, 150))
        self.overlay_layout.addWidget(panel, alignment=Qt.AlignmentFlag.AlignCenter)

    def loading_screen(self, window):
        # Configuración de la pantalla
        self.setWindowTitle("Cargando")
        
        #Frame que muestra los datos
        panel = QFrame(self)
        panel.setObjectName("loadingPanel")
        self.add_panel(panel)

        #Layout del panel
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(20, 20, 20, 20)
        panel_layout.setSpacing(0)

        #El ícono de carga
        panel_layout.addWidget(
            LoadingSpinner(panel),
            alignment=Qt.AlignmentFlag.AlignCenter,
        )

        return self