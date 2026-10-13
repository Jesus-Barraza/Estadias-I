from PySide6.QtCore import QSize, Qt  # type: ignore[import-not-found]
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)  # type: ignore[import-not-found]


class Interface:
    def __init__(self, window):
        super().__init__()
        window.setWindowTitle("Programa de licencias")
        window.resize(700, 350)
        self.mainmenu(window)

    def mainmenu(self, window):
        #Widget central
        central_widget = QWidget(window)
        #central_widget.setStyleSheet("background-color: grey;")

        #Layout principal
        main_layout = QVBoxLayout(central_widget)

        #Título
        title = QLabel("Programa de licencias")
        main_layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Layout de los botones
        buttons_layout = QHBoxLayout()
        main_layout.addLayout(buttons_layout)

        #Botón de login
        login = QPushButton("Iniciar sesión")
        login.setFixedSize(QSize(300, 100))
        buttons_layout.addStretch()
        buttons_layout.addWidget(login, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Botón de acerca de
        about = QPushButton("Acerca de")
        about.setFixedSize(QSize(200, 75))
        buttons_layout.addWidget(about, alignment=Qt.AlignmentFlag.AlignHCenter)
        buttons_layout.addStretch()

        #Centralizar widget central
        window.setCentralWidget(central_widget)