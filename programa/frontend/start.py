from PySide6.QtCore import QSize, Qt  # type: ignore[import-not-found]
from PySide6.QtWidgets import (
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
    QFrame,
    QDialog,
    QHBoxLayout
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
        panel.setFixedSize(1280, 720)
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
        login.clicked.connect(lambda: Subscreen(window).iniciar_sesion().exec())

        # Botón de acerca de
        about = QPushButton("Acerca de")
        about.setFixedSize(QSize(200, 75))
        buttons_layout.addWidget(about, alignment=Qt.AlignmentFlag.AlignHCenter)
        buttons_layout.addStretch()

        #Abrir la pantalla de acerca de
        about.clicked.connect(lambda: self.about(window))

        # Añadir el panel al contenedor central
        root_layout.addWidget(panel, alignment=Qt.AlignmentFlag.AlignCenter)

    def about(self, window):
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
        panel.setFixedSize(1280, 720)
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

        # Layout de textos
        texts_layout = QVBoxLayout()
        main_layout.addLayout(texts_layout)

        #Layout de título (temporal hasta ver cómo hacer esto)
        title_layout = QHBoxLayout()
        texts_layout.addLayout(title_layout)

        #Botón de retornar
        back = QPushButton("Retornar")
        back.setFixedSize(QSize(100, 55))
        title_layout.addWidget(back, alignment=Qt.AlignmentFlag.AlignVCenter)
        title_layout.addStretch()

        #Función de botón de retorno
        back.clicked.connect(lambda: self.mainmenu(window))

        #Título
        title = QLabel("Programa de licencias")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        title_layout.addWidget(title)

        #Descripción
        desc = QLabel("El programa de estadías fue desarrollada para unas prácticas profesionales, puedes encontrar el link del proyecton en el enlace de github")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        texts_layout.addWidget(desc)

        #Dato del desarrollador
        dev = QLabel("Programa desarrollado por: Jesús Barraza")
        dev.setAlignment(Qt.AlignmentFlag.AlignCenter)
        texts_layout.addWidget(dev)

        # Layout de botones
        buttons_layout = QVBoxLayout()
        main_layout.addLayout(buttons_layout)

        #Botón de términos y condiciones
        terms = QPushButton("Términos y condiciones")
        terms.setFixedSize(QSize(200, 75))
        buttons_layout.addWidget(terms, alignment=Qt.AlignmentFlag.AlignHCenter)
        buttons_layout.addStretch()

        #Función del botón de términos
        terms.clicked.connect(lambda: Subscreen(window).terminos_condiciones().exec())

        #Botón de políticas de privacidad
        policy = QPushButton("Políticas de privacidad")
        policy.setFixedSize(QSize(200, 75))
        buttons_layout.addWidget(policy, alignment=Qt.AlignmentFlag.AlignHCenter)
        buttons_layout.addStretch()

        #Función del botón de políticas
        policy.clicked.connect(lambda: Subscreen(window).politicas_privacidad().exec())

        # Añadir el panel al contenedor central
        root_layout.addWidget(panel, alignment=Qt.AlignmentFlag.AlignCenter)
        

class Subscreen(QDialog):
    def __init__(self, parent=None):
        #Inicializador y pantalla
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setWindowModality(Qt.WindowModality.WindowModal)

    def iniciar_sesion(self):
        #Configuración de la pantalla
        self.setWindowTitle("Iniciar sesión")
        self.setFixedSize(330, 550)
        
        #Layout de la subpantalla
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        #Frame que muestra los datos
        panel = QFrame(self)
        panel.setObjectName("loginPanel")
        panel.setStyleSheet("""
            QFrame#loginPanel {
                border: 4px solid black;
                background-color: grey;
            }
        """)
        layout.addWidget(panel)

        #Layout del panel
        panel_layout = QVBoxLayout(panel)
        title = QLabel("Iniciar sesión", panel)
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        panel_layout.addWidget(title)

        #Linea importantísima para que funcione
        return self

    def terminos_condiciones(self):
        #Configuración de la pantalla
        self.setWindowTitle("Términos y condiciones")
        self.setFixedSize(330, 550)
        
        #Layout de la subpantalla
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        #Frame que muestra los datos
        panel = QFrame(self)
        panel.setObjectName("loginPanel")
        panel.setStyleSheet("""
            QFrame#loginPanel {
                border: 4px solid black;
                background-color: grey;
            }
        """)
        layout.addWidget(panel)

        #Layout del panel
        panel_layout = QVBoxLayout(panel)
        title = QLabel("Términos y condiciones", panel)
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        panel_layout.addWidget(title)

        #Linea importantísima para que funcione
        return self

    def politicas_privacidad(self):
        #Configuración de la pantalla
        self.setWindowTitle("Políticas de privacidad")
        self.setFixedSize(330, 550)
        
        #Layout de la subpantalla
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        #Frame que muestra los datos
        panel = QFrame(self)
        panel.setObjectName("loginPanel")
        panel.setStyleSheet("""
            QFrame#loginPanel {
                border: 4px solid black;
                background-color: grey;
            }
        """)
        layout.addWidget(panel)

        #Layout del panel
        panel_layout = QVBoxLayout(panel)
        title = QLabel("Políticas de privacidad", panel)
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        panel_layout.addWidget(title)

        #Linea importantísima para que funcione
        return self

    def showEvent(self, event):
        super().showEvent(event)
        if self.parentWidget() is not None:
            center = self.parentWidget().mapToGlobal(
                self.parentWidget().rect().center()
            )
            self.move(center - self.rect().center())