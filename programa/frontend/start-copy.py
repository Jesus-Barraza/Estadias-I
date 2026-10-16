from PySide6.QtCore import QSize, Qt  # type: ignore[import-not-found]
from PySide6.QtWidgets import (
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
    QFrame,
    QDialog,
)  # type: ignore[import-not-found]


class Interface():
    def __init__(self, window):
        super().__init__()
        window.setWindowTitle("Programa de licencias")
        window.resize(1920, 1080)
        self.mainmenu(window)

    def mainmenu(self, window):
        # Widget central
        central_widget = QWidget(window)
        window.setCentralWidget(central_widget)

        # Layout principal del contenedor central
        root_layout = QVBoxLayout(central_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Frame principal
        panel = QFrame(central_widget)
        panel.setObjectName("panel")
        panel.setFixedSize(570, 400)
        # Borde negro del contenedor
        panel.setStyleSheet("""
            QFrame#panel {
                border: 4px solid black;
                background-color: #121212;
            }
        """)

        # Layout del panel
        main_layout = QVBoxLayout(panel)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # Título
        title = QLabel("Programa de licencias")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)

        # Layout de los botones
        buttons_layout = QVBoxLayout()
        main_layout.addLayout(buttons_layout)

        # Botón de login
        login = QPushButton("Iniciar sesión")
        login.setFixedSize(QSize(300, 100))
        buttons_layout.addStretch()
        buttons_layout.addWidget(login, alignment=Qt.AlignmentFlag.AlignHCenter)

        # Abrir el inicio de sesión encima de la pantalla principal
        login.clicked.connect(lambda: Subscreen(window).iniciarSesion().exec())

        # Botón de acerca de
        about = QPushButton("Acerca de")
        about.setFixedSize(QSize(200, 75))
        buttons_layout.addWidget(about, alignment=Qt.AlignmentFlag.AlignHCenter)
        buttons_layout.addStretch()

        # Añadir el panel al contenedor central
        root_layout.addWidget(panel, alignment=Qt.AlignmentFlag.AlignCenter)

class Subscreen(QDialog):
    def __init__(self, parent=None):
        #Inicialización normal
        super().__init__(parent)

        #Configuración de la ventana persé
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setWindowModality(Qt.WindowModality.WindowModal)

        #Layout
        self.layout = QVBoxLayout(self)

    def showEvent(self, event):
        #Función de mostrar evento
        super().showEvent(event)
        if self.parentWidget() is not None:
            center = self.parentWidget().mapToGlobal(
                self.parentWidget().rect().center()
            )
            self.move(center - self.rect().center())

    def iniciarSesion(self):
        #Detalles específicos de la ventana
        self.setWindowTitle("Iniciar sesión")
        self.setFixedSize(330, 550)
        self.layout.setContentsMargins(20, 20, 20, 20)

        #Frame principal y configuración
        panel = QFrame(self)
        panel.setObjectName("loginPanel")
        panel.setStyleSheet("""
            QFrame#loginPanel {
                border: 4px solid black;
                background-color: grey;
            }
        """)
        self.layout.addWidget(panel)

        #Panel de la pantalla
        panel_layout = QVBoxLayout(panel)

        #Título
        title = QLabel("Iniciar sesión", panel)
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        panel_layout.addWidget(title)
