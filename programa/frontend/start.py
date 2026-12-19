#Importaciones
from PySide6.QtCore import (
    QSettings,
    QEvent,
    QSize,
    Qt,
    QObject,
    QThread,
    Signal,
    Slot,
)  # type: ignore[import-not-found]
from PySide6.QtWidgets import (
    QLabel,
    QPushButton,
    QGridLayout,
    QHBoxLayout,
    QVBoxLayout,
    QWidget,
    QFrame,
    QLineEdit,
    QTextBrowser
)  # type: ignore[import-not-found]
from PySide6.QtGui import QPixmap, QIcon # type: ignore[import-not-found]
from .model.start_funct import validar_login, buscar_admin, new_register
from .component.message import Alert, AlertType, AlertAction
from .component.loading import LoadingScreen
from .component.update_screen import ActualizarPantalla
from .menu import Interfaz
from pathlib import Path
import webbrowser

#Función para determinar el modo oscuro
def dark_mode_enabled():
    return QSettings().value("appearance/dark_mode", False, type=bool)

#Clase para cargar el login
class LoginWorker(QObject):
    #Función completo
    completed = Signal(bool, bool, str)

    #Inicializador con los datos
    def __init__(self, correo, contrasena):
        super().__init__()
        self.correo = correo
        self.contrasena = contrasena

    #Un slot que emite el completador (primera vez que veo esto btw)
    @Slot()
    def run(self):
        self.completed.emit(*validar_login(self.correo, self.contrasena))

#Clase para cargar el registro
class RegisterWorker(QObject):
    #Completo
    completed = Signal(bool, str)

    #Inicializador
    def __init__(self, nombre, correo, contrasena, confirmar):
        super().__init__()
        self.datos = nombre, correo, contrasena, confirmar

    #Slot que permite el completador
    @Slot()
    def run(self):
        self.completed.emit(*new_register(*self.datos))

#Clase para cargar la búsqueda de admin
class BuscarAdminWorker(QObject):
    completed = Signal(bool, str)

    @Slot()
    def run(self):
        try:
            existe, error = buscar_admin()
        except Exception as error:
            self.completed.emit(
                False,
                f"No se pudo verificar la cuenta administradora: {error}",
            )
            return
        self.completed.emit(existe, error)


class Interface(QObject):
    def __init__(self, window):
        # Datos de la pantalla y abrir menu principal
        super().__init__(window)
        self.window = window
        self._admin_thread = None
        self._admin_worker = None
        self._admin_loading = None
        window.setWindowTitle("Programa de licencias")
        #window.setMaxumumSize(1920, 1080)
        window.setMinimumSize(1280, 720)
        #window.resize(1920, 1080)
        style_path = Path(__file__).resolve().parent / "style" / "start.qss"
        css = style_path.read_text(encoding="utf-8")
        window.setStyleSheet(css)
        self.mainmenu(window)
        self.update_screen = ActualizarPantalla(window)
        self.update_button.clicked.connect(self.update_screen.comprobar_manualmente)

        #Inicio de verificación de admin
        self._start_admin_check()

    #Función de admin
    def _start_admin_check(self):
        loading = LoadingScreen(self.window)
        loading.setGeometry(self.window.rect())
        loading.loading_screen(self.window)
        loading.show()
        loading.raise_()
        self._admin_loading = loading

        #La cadena y el worker
        thread = QThread(self.window)
        worker = BuscarAdminWorker()
        worker.moveToThread(thread)

        #Funciones para el worker
        thread.started.connect(worker.run)
        worker.completed.connect(self._on_admin_checked)
        worker.completed.connect(thread.quit)
        worker.completed.connect(worker.deleteLater)
        thread.finished.connect(thread.deleteLater)

        #Inicio de la cadena
        self._admin_thread = thread
        self._admin_worker = worker
        thread.start()

    #Función de slot de admin
    @Slot(bool, str)
    def _on_admin_checked(self, existe, error):
        loading = self._admin_loading
        self._admin_loading = None
        if loading is not None:
            loading.close()

        if error:
            Alert(
                parent=self.window,
                type="Error",
                title="Error de la base de datos",
                message=error,
                alert_type=AlertType.ERROR,
                actions=(AlertAction.OK,),
            ).exec()
            self.update_screen.comprobar_al_inicio()
        elif not existe:
            registration_screen = self.show_subscreen(
                self.window,
                lambda screen: screen.registro(),
                (700, 550),
                (1195, 800),
            )
            registration_screen.destroyed.connect(
                self.update_screen.comprobar_al_inicio
            )
        else:
            self.update_screen.comprobar_al_inicio()

        self._admin_thread = None
        self._admin_worker = None

    def mainmenu(self, window):
        # Widget central
        central_widget = QWidget(window)
        central_widget.setObjectName("main_widget")
        window.setCentralWidget(central_widget)

        # Layout principal del contenedor central
        root_layout = QVBoxLayout(central_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Frame principal
        panel = QFrame(central_widget)
        panel.setObjectName("main_panel")
        panel.setMaximumSize(1280, 870)
        panel.setMinimumSize(850, 580)
        self.panel = panel

        # Marco interior para dejar visible el fondo degradado
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(25, 25, 25, 25)

        panel_content = QFrame(panel)
        panel_content.setObjectName("main_panel_content")
        panel_layout.addWidget(panel_content)

        # Layout del contenido del panel
        main_layout = QGridLayout(panel_content)
        main_layout.setContentsMargins(40, 20, 40, 20)
        main_layout.setRowStretch(1, 1)
        main_layout.setRowStretch(3, 1)

        # Título
        title = QLabel("PROGRAMA DE LICENCIAS")
        title.setObjectName("main_title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title, 0, 0)

        # Logo de PC Zone
        image = QLabel()
        logo_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "logo-pczone_nobg.svg"
        logo = QPixmap(str(logo_path))
        if logo.isNull():
            raise RuntimeError(f"No se pudo cargar el logo: {logo_path}")
        image.setPixmap(
            logo.scaled(
                QSize(360, 360),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )
        image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(image, 1, 0)

        # Botón de login
        login = QPushButton("Iniciar sesión")
        login.setObjectName("session_btn")
        login.setFixedSize(QSize(250, 80))
        main_layout.addWidget(login, 2, 0, alignment=Qt.AlignmentFlag.AlignHCenter)

        # Abrir el inicio de sesión encima de la pantalla principal
        login.clicked.connect(
            lambda: self.show_subscreen(
                window, lambda screen: screen.iniciar_sesion(window), (470, 605), (705, 905)
            )
        )

        # Botón de acerca de
        about = QPushButton("Acerca de")
        about.setObjectName("about_btn")
        about.setFixedSize(QSize(175, 70))
        main_layout.addWidget(about, 3, 0, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Abrir la pantalla de acerca de
        about.clicked.connect(lambda: self.about(window))

        #Botón de actualizaciones
        update_button = QPushButton("Buscar actualizaciones")
        update_button.setObjectName("update_check_btn")
        update_button.setFixedHeight(50)
        update_button.setFixedWidth(400)
        update_button.setToolTip("Comprobar si hay una versión nueva")
        main_layout.addWidget(
            update_button,
            4,
            0,
            alignment=Qt.AlignmentFlag.AlignHCenter,
        )
        self.update_button = update_button

        # Añadir el panel al contenedor central
        root_layout.addWidget(panel, alignment=Qt.AlignmentFlag.AlignCenter)

    def about(self, window):
        # Widget central
        central_widget = QWidget(window)
        central_widget.setObjectName("about_widget")
        window.setCentralWidget(central_widget)

        # Layout principal del contenedor central
        root_layout = QVBoxLayout(central_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Frame principal
        panel = QFrame(central_widget)
        panel.setObjectName("panel")
        panel.setMaximumSize(1280, 870)
        panel.setMinimumSize(850, 580)
        self.panel = panel

        # Layout del panel
        main_layout = QGridLayout(panel)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setRowStretch(1, 1)
        main_layout.setRowStretch(2, 1)
        #main_layout.setRowStretch(7, 1)

        # Botón de retorno
        back = QPushButton("")
        back.setObjectName("back")
        back.setFixedSize(QSize(75, 75))
        return_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "back_arrow.svg"
        back.setIcon(QIcon(str(return_path)))
        back.setIconSize(QSize(70, 70))
        main_layout.addWidget(back, 0, 0, alignment=Qt.AlignmentFlag.AlignVCenter)
        main_layout.setColumnStretch(0, 0)

        #Función de botón de retorno
        back.clicked.connect(lambda: self.mainmenu(window))

        #Título
        about_title = QLabel("Programa de licencias")
        about_title.setObjectName("about_title")
        about_title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        main_layout.addWidget(about_title, 0, 1, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Botón de github
        github = QPushButton("")
        github.setObjectName("github_btn")
        github.setFixedSize(QSize(75, 75))
        github_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "github-icon.svg"
        github.setIcon(QIcon(str(github_path)))
        github.setIconSize(QSize(70, 70))
        main_layout.addWidget(github, 0, 2, alignment=Qt.AlignmentFlag.AlignRight)
        main_layout.setColumnStretch(0, 0)

        #Función de botón de github
        github.clicked.connect(lambda: webbrowser.open("https://github.com/Jesus-Barraza/Estadias-I"))

        #Descripción
        desc = QLabel("El programa de estadías fue desarrollada para \n unas prácticas profesionales, puedes encontrar el \n link del proyecto en el enlace de github")
        desc.setObjectName("desc_label")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(desc, 1, 1)

        #Dato del desarrollador
        dev = QLabel("Programa desarrollado por: Jesús Barraza")
        dev.setObjectName("dev_label")
        dev.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(dev, 2, 1)

        #Botón de términos y condiciones
        terms = QPushButton("Términos y condiciones")
        terms.setObjectName("terms_btn")
        terms.setFixedSize(QSize(250, 75))

        #Función del botón de términos
        terms.clicked.connect(
            lambda: self.show_subscreen(
                window, lambda screen: screen.terminos_condiciones(), (845, 580), (1270, 870)
            )
        )

        #Botón de políticas de privacidad
        policy = QPushButton("Políticas de privacidad")
        policy.setObjectName("policy_btn")
        policy.setFixedSize(QSize(250, 75))

        #Función del botón de políticas
        policy.clicked.connect(
            lambda: self.show_subscreen(
                window, lambda screen: screen.politicas_privacidad(), (845, 580), (1270, 870)
            )
        )

        #Layout de los botones de uso
        buttons_layout = QVBoxLayout()
        buttons_layout.setContentsMargins(0, 0, 0, 0)
        buttons_layout.setSpacing(16)
        buttons_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        buttons_layout.addWidget(terms, alignment=Qt.AlignmentFlag.AlignHCenter)
        buttons_layout.addWidget(policy, alignment=Qt.AlignmentFlag.AlignHCenter)
        main_layout.addLayout(
            buttons_layout,
            3,
            1,
            4,
            1,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )

        #Botón de la UTD
        utd = QPushButton("")
        utd.setObjectName("utd_btn")
        utd.setFixedSize(QSize(285, 285))
        utd_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "utd-seeklogo.svg"
        utd.setIcon(QIcon(str(utd_path)))
        utd.setIconSize(QSize(285, 155))
        main_layout.addWidget(utd, 3, 0, 4, 1, alignment=Qt.AlignmentFlag.AlignVCenter)

        #Función de botón de la UTD
        utd.clicked.connect(lambda: webbrowser.open("https://utd.edu.mx/"))

        #Botón de PC Zone
        pczone = QPushButton("")
        pczone.setObjectName("pczone_btn")
        pczone.setFixedSize(QSize(285, 285))
        pczone_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "logo-pczone_nobg.svg"
        pczone.setIcon(QIcon(str(pczone_path)))
        pczone.setIconSize(QSize(280, 280))
        main_layout.addWidget(pczone, 3, 2, 4, 1, alignment=Qt.AlignmentFlag.AlignVCenter)

        #Función de botón de la UTD
        pczone.clicked.connect(lambda: webbrowser.open("https://www.facebook.com/pczonedgo/"))

        # Añadir el panel al contenedor central
        root_layout.addWidget(panel, alignment=Qt.AlignmentFlag.AlignCenter)

    #Subventana
    def show_subscreen(self, parent_window, build_screen, min_size, max_size):
        screen = Subscreen(parent_window, min_size, max_size)
        build_screen(screen)
        screen.setGeometry(parent_window.rect())
        screen.show()
        screen.raise_()
        return screen


class Subscreen(QWidget):
    def __init__(self, parent, min_size, max_size):
        super().__init__(parent)
        self.setObjectName("subscreenOverlay")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        self.min_size = min_size
        self.max_size = max_size

        #Componentes de la pantalla de carga
        self._login_thread = None
        self._login_worker = None
        self._register_thread = None
        self._login_thread = None
        self._loading_screen = None

        #Layout general
        self.overlay_layout = QVBoxLayout(self)
        self.overlay_layout.setContentsMargins(0, 0, 0, 0)
        self.overlay_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        parent.installEventFilter(self)

    def eventFilter(self, watched, event):
        if watched is self.parentWidget() and event.type() == QEvent.Type.Resize:
            self.setGeometry(watched.rect())
        return super().eventFilter(watched, event)

    #El slot en el subscreen (con la clase asumo)
    @Slot(bool, bool, str)
    def _on_login_completed(self, verified, is_admin, message):
        #Cuando se completa
        loading_screen = self._loading_screen
        self._loading_screen = None
        if loading_screen is not None:
            loading_screen.close()

        #Funciones si se completan
        self._login_worker = None
        self._login_thread = None
        self._login_button.setEnabled(True)
        self._login_error_label.setText(message)

        #Verifica
        if verified:
            self._login_window.setProperty("is_admin", is_admin)
            self.close()
            Interfaz(self._login_window)
 
    @Slot(bool, str)
    def _on_register_comp(self, verified, message):
        #Pantalla de carga
        loading_screen = self._loading_screen
        self._loading_screen = None
        if loading_screen is not None:
            loading_screen.close()

        #Funciones si se completan
        self._register_worker = None
        self._register_thread = None
        self._register_button.setEnabled(True)
        self._register_error_label.setText(message)

        #Verificación
        if verified:
            self.close()

    def add_panel(self, panel):
        panel.setMinimumSize(*self.min_size)
        panel.setMaximumSize(*self.max_size)
        self.overlay_layout.addWidget(panel, alignment=Qt.AlignmentFlag.AlignCenter)

    def iniciar_sesion(self, window):
        # Configuración de la pantalla
        self.setWindowTitle("Iniciar sesión")

        #Frame que muestra los datos
        panel = QFrame(self)
        panel.setObjectName("loginPanel")
        self.add_panel(panel)

        #Layout del panel
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(20, 18, 20, 28)
        panel_layout.setSpacing(0)

        #Botón de retorno
        close = QPushButton("", panel)
        close.setObjectName("close")
        close.setFixedSize(QSize(75, 75))
        return_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "back_arrow.svg"
        close.setIcon(QIcon(str(return_path)))
        close.setIconSize(QSize(70, 70))
        close.clicked.connect(self.close)

        # Título
        session_title = QLabel("Iniciar sesión", panel)
        session_title.setObjectName("session_title")
        session_title.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        #Layout del texto
        header_layout = QGridLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setColumnStretch(0, 1)
        header_layout.setColumnStretch(1, 2)
        header_layout.setColumnStretch(2, 1)
        header_layout.addWidget(close, 0, 0, alignment=Qt.AlignmentFlag.AlignLeft)
        header_layout.addWidget(session_title, 0, 1)
        panel_layout.addLayout(header_layout)
        panel_layout.addSpacing(28)

        form_layout = QVBoxLayout()
        form_layout.setContentsMargins(0, 0, 0, 0)
        form_layout.setSpacing(12)

        # Componentes del correo electrónico
        #Imagen
        mail_image = QLabel(panel)
        mail_image.setObjectName("mail_image")
        mail_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "mail.svg"
        mail_pix = QPixmap(str(mail_path))
        if mail_pix.isNull():
            raise RuntimeError(f"No se pudo cargar el logo: {mail_path}")
        mail_image.setPixmap(
            mail_pix.scaled(
                QSize(60, 55),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )
        mail_image.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        #Texto
        mail_text = QLabel("Correo electrónico", panel)
        mail_text.setObjectName("mail_text")
        mail_label_layout = QHBoxLayout()
        mail_label_layout.setContentsMargins(0, 0, 0, 0)
        mail_label_layout.setSpacing(12)
        mail_label_layout.addWidget(mail_image)
        mail_label_layout.addWidget(mail_text)
        mail_label_layout.addStretch(1)
        form_layout.addLayout(mail_label_layout)

        #Lineedit
        mail = QLineEdit(panel)
        mail.setObjectName("mail")
        mail.setMaxLength(75)
        mail.setFixedHeight(75)
        form_layout.addWidget(mail)
        form_layout.addSpacing(12)

        # Componentes de contraseña
        #Imagen
        pass_image = QLabel(panel)
        pass_image.setObjectName("pass_image")
        pass_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "key.svg"
        pass_pix = QPixmap(str(pass_path))
        if pass_pix.isNull():
            raise RuntimeError(f"No se pudo cargar el logo: {pass_path}")
        pass_image.setPixmap(
            pass_pix.scaled(
                QSize(60, 55),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )
        pass_image.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        #Texto
        pass_text = QLabel("Contraseña", panel)
        pass_text.setObjectName("pass_text")
        pass_label_layout = QHBoxLayout()
        pass_label_layout.setContentsMargins(0, 0, 0, 0)
        pass_label_layout.setSpacing(12)
        pass_label_layout.addWidget(pass_image)
        pass_label_layout.addWidget(pass_text)
        pass_label_layout.addStretch(1)
        form_layout.addLayout(pass_label_layout)

        #Lineedit
        password = QLineEdit(panel)
        password.setObjectName("password")
        password.setEchoMode(QLineEdit.EchoMode.Password)
        password.setFixedHeight(75)

        #Botón de privacidad
        show_btn = QPushButton("", panel)
        show_btn.setObjectName("show_btn")
        show_btn.setFixedSize(QSize(55, 55))
        show_return_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "eye.svg"
        hide_return_path = Path(__file__).resolve().parent.parent / "resources" / "svg" /"eye_neg.svg"
        show_icon = QIcon(str(show_return_path))
        hide_icon = QIcon(str(hide_return_path))
        show_btn.setIcon(show_icon)
        show_btn.setIconSize(QSize(45, 45))

        #Layout de la inserción de contraseña
        password_layout = QGridLayout()
        password_layout.setContentsMargins(0, 0, 8, 15)
        password_layout.setSpacing(0)
        password_layout.addWidget(password, 0, 0)
        password_layout.addWidget(show_btn, 0, 0, alignment=Qt.AlignmentFlag.AlignRight)
        form_layout.addLayout(password_layout)
        panel_layout.addLayout(form_layout)

        #Función del botón de privacidad
        def toggle_privacy():
            is_password_hidden = password.echoMode() == QLineEdit.EchoMode.Password
            password.setEchoMode(
                QLineEdit.EchoMode.Normal if is_password_hidden else QLineEdit.EchoMode.Password
            )
            show_btn.setIcon(show_icon if is_password_hidden else hide_icon)

        show_btn.clicked.connect(toggle_privacy)

        # Botón de seguir
        button_login = QPushButton("Login", panel)
        button_login.setObjectName("button_login")
        button_login.setDefault(True)
        button_login.setFixedSize(QSize(290, 75))

        #Texto de error (por si sale error)
        err_text = QLabel("", panel)
        err_text.setObjectName("err_text")
        panel_layout.addStretch(1)
        panel_layout.addWidget(button_login, alignment=Qt.AlignmentFlag.AlignHCenter)
        panel_layout.addWidget(err_text, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Función del botón
        def login(mail, password, err_text):
            correo = mail.text().strip()
            contrasena = password.text().strip()

            #Nombramiento de los atributos
            self._login_window = window
            self._login_button = button_login
            self._login_error_label = err_text
            button_login.setEnabled(False)

            #Componentes de la pantalla de carga
            loading_screen = LoadingScreen(self)
            self._loading_screen = loading_screen
            loading_screen.setGeometry(self.rect())
            loading_screen.loading_screen(window)
            loading_screen.show()
            loading_screen.raise_()

            #Creación del hilo de componente y ajusta parámetros
            thread = QThread(window)
            worker = LoginWorker(correo, contrasena)
            worker.moveToThread(thread)
            thread.started.connect(worker.run)
            worker.completed.connect(self._on_login_completed)
            worker.completed.connect(thread.quit)
            worker.completed.connect(worker.deleteLater)
            thread.finished.connect(thread.deleteLater)

            #Crea el componente
            self._login_thread = thread
            self._login_worker = worker
            thread.start()

        button_login.clicked.connect(lambda: login(mail, password, err_text))

        return self

    def terminos_condiciones(self):
        # Configuración de la pantalla
        self.setWindowTitle("Términos y condiciones")

        #Frame que muestra los datos
        panel = QFrame(self)
        panel.setObjectName("termsPanel")
        self.add_panel(panel)

        #Layout del panel
        panel_layout = QGridLayout(panel)
        panel_layout.setRowStretch(1, 1)
        panel_layout.setColumnStretch(0, 0)
        panel_layout.setColumnStretch(1, 1)

        #Botón de retorno
        close = QPushButton("", panel)
        close.setObjectName("close")
        close.setFixedSize(QSize(75, 75))
        return_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "back_arrow.svg"
        close.setIcon(QIcon(str(return_path)))
        close.setIconSize(QSize(70, 70))
        panel_layout.addWidget(close, 0, 0)
        close.clicked.connect(self.close)

        # Título
        terms_title = QLabel("Términos y condiciones", panel)
        terms_title.setObjectName("terms_title")
        terms_title.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        panel_layout.addWidget(terms_title, 0, 1)
        panel_layout.setColumnMinimumWidth(2, close.width())

        #Barra superior
        separator = QFrame(panel)
        separator.setObjectName("terms_separator")
        separator.setFixedHeight(10)
        panel_layout.addWidget(separator, 1, 0, 1, 3)

        #Texto (importado de un bloc de notas)
        legal_path = Path(__file__).resolve().parent.parent / "legal" / "terminos_condiciones.txt"
        text = legal_path.read_text(encoding="utf-8")
        terms_text = QTextBrowser(panel)
        terms_text.setObjectName("terms_text")
        terms_text.setMarkdown(text)
        terms_text.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        #Escroll de la barra de términos
        policy_scrollbar = terms_text.verticalScrollBar()
        policy_scrollbar.setObjectName("terms_scrollbar")
        policy_scrollbar.style().unpolish(policy_scrollbar)
        policy_scrollbar.style().polish(policy_scrollbar)
        policy_scrollbar.setFixedWidth(18)
        panel_layout.addWidget(terms_text, 2, 0, 2, 3)

        return self

    def politicas_privacidad(self):
        # Configuración de la pantalla
        self.setWindowTitle("Políticas de privacidad")

        #Frame que muestra los datos
        panel = QFrame(self)
        panel.setObjectName("policyPanel")
        self.add_panel(panel)

        #Layout del panel
        panel_layout = QGridLayout(panel)
        panel_layout.setRowStretch(2, 1)
        panel_layout.setColumnStretch(0, 0)
        panel_layout.setColumnStretch(1, 1)

        #Botón de cerrado
        close = QPushButton("", panel)
        close.setObjectName("close")
        close.setFixedSize(QSize(75, 75))
        return_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "back_arrow.svg"
        close.setIcon(QIcon(str(return_path)))
        close.setIconSize(QSize(70, 70))
        panel_layout.addWidget(close, 0, 0)
        close.clicked.connect(self.close)

        # Título
        policy_title = QLabel("Políticas de privacidad", panel)
        policy_title.setObjectName("policy_title")
        policy_title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        panel_layout.addWidget(policy_title, 0, 1)
        panel_layout.setColumnMinimumWidth(2, close.width())

        #Barra superior
        separator = QFrame(panel)
        separator.setObjectName("policy_separator")
        separator.setFixedHeight(10)
        panel_layout.addWidget(separator, 1, 0, 1, 3)

        #Texto (importado de un bloc de notas)
        legal_path = Path(__file__).resolve().parent.parent / "legal" / "privacidad.txt"
        text = legal_path.read_text(encoding="utf-8")
        cond_text = QTextBrowser(panel)
        cond_text.setMarkdown(text)
        cond_text.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        cond_text.setObjectName("cond_text")
        cond_text.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)

        #Escroll de la barra de políticas
        policy_scrollbar = cond_text.verticalScrollBar()
        policy_scrollbar.setObjectName("policy_scrollbar")
        policy_scrollbar.style().unpolish(policy_scrollbar)
        policy_scrollbar.style().polish(policy_scrollbar)
        policy_scrollbar.setFixedWidth(18)
        panel_layout.addWidget(cond_text, 2, 0, 1, 3)

        return self

    #Registro
    def registro(self, window):
        # Configuración de la pantalla
        self.setWindowTitle("Primer registro")

        #Frame que muestra los datos
        panel = QFrame(self)
        panel.setObjectName("registerPanel")
        self.add_panel(panel)

        #Layout del panel
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(24, 8, 24, 8)
        panel_layout.setSpacing(0)

        # Título
        register_title = QLabel("Registrar un administrador", panel)
        register_title.setObjectName("register_title")
        register_title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        header_layout = QGridLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setColumnStretch(0, 1)
        header_layout.setColumnStretch(1, 2)
        header_layout.setColumnStretch(2, 1)
        header_layout.addWidget(register_title, 0, 1)
        panel_layout.addLayout(header_layout)
        panel_layout.addSpacing(4)

        #Layout del formulario
        form_layout = QVBoxLayout()
        form_layout.setContentsMargins(0, 0, 0, 0)
        form_layout.setSpacing(4)

        # Componentes del ususario
        #Imagen
        user_image = QLabel(panel)
        user_image.setObjectName("user_image")
        user_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "users.svg"
        user_pix = QPixmap(str(user_path))
        if user_pix.isNull():
            raise RuntimeError(f"No se pudo cargar el logo: {user_path}")
        user_image.setPixmap(
            user_pix.scaled(
                QSize(40, 38),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )
        user_image.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        #Texto
        user_text = QLabel("Nombre de usuario", panel)
        user_text.setObjectName("user_text")
        user_label_layout = QHBoxLayout()
        user_label_layout.setContentsMargins(0, 0, 0, 0)
        user_label_layout.setSpacing(12)
        user_label_layout.addWidget(user_image)
        user_label_layout.addWidget(user_text)
        user_label_layout.addStretch(1)
        form_layout.addLayout(user_label_layout)

        #Lineedit
        user = QLineEdit(panel)
        user.setObjectName("user")
        user.setMaxLength(75)
        user.setFixedHeight(50)
        form_layout.addWidget(user)

        # Componentes del correo electrónico
        #Imagen
        mail_image = QLabel(panel)
        mail_image.setObjectName("mail_image")
        mail_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "mail.svg"
        mail_pix = QPixmap(str(mail_path))
        if mail_pix.isNull():
            raise RuntimeError(f"No se pudo cargar el logo: {mail_path}")
        mail_image.setPixmap(
            mail_pix.scaled(
                QSize(40, 38),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )
        mail_image.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        #Texto
        mail_text = QLabel("Correo electrónico", panel)
        mail_text.setObjectName("mail_text")
        mail_label_layout = QHBoxLayout()
        mail_label_layout.setContentsMargins(0, 0, 0, 0)
        mail_label_layout.setSpacing(12)
        mail_label_layout.addWidget(mail_image)
        mail_label_layout.addWidget(mail_text)
        mail_label_layout.addStretch(1)
        form_layout.addLayout(mail_label_layout)

        #Lineedit
        mail = QLineEdit(panel)
        mail.setObjectName("mail")
        mail.setMaxLength(75)
        mail.setFixedHeight(50)
        form_layout.addWidget(mail)

        # Componentes de contraseña
        #Imagen
        pass_image = QLabel(panel)
        pass_image.setObjectName("pass_image")
        pass_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "key.svg"
        pass_pix = QPixmap(str(pass_path))
        if pass_pix.isNull():
            raise RuntimeError(f"No se pudo cargar el logo: {pass_path}")
        pass_image.setPixmap(
            pass_pix.scaled(
                QSize(40, 38),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )
        pass_image.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        #Texto
        pass_text = QLabel("Contraseña", panel)
        pass_text.setObjectName("pass_text")
        pass_label_layout = QHBoxLayout()
        pass_label_layout.setContentsMargins(0, 0, 0, 0)
        pass_label_layout.setSpacing(12)
        pass_label_layout.addWidget(pass_image)
        pass_label_layout.addWidget(pass_text)
        pass_label_layout.addStretch(1)
        form_layout.addLayout(pass_label_layout)

        #Lineedit
        password = QLineEdit(panel)
        password.setObjectName("password")
        password.setEchoMode(QLineEdit.EchoMode.Password)
        password.setFixedHeight(50)

        #Botón de privacidad
        show_btn = QPushButton("", panel)
        show_btn.setObjectName("show_btn")
        show_btn.setFixedSize(QSize(45, 45))
        show_return_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "eye.svg"
        hide_return_path = Path(__file__).resolve().parent.parent / "resources" / "svg" /"eye_neg.svg"
        show_icon = QIcon(str(show_return_path))
        hide_icon = QIcon(str(hide_return_path))
        show_btn.setIcon(show_icon)
        show_btn.setIconSize(QSize(38, 38))

        #Layout de la contraseña (LineEdit)
        password_layout = QGridLayout()
        password_layout.setContentsMargins(0, 0, 8, 0)
        password_layout.setSpacing(0)
        password_layout.addWidget(password, 0, 0)
        password_layout.addWidget(show_btn, 0, 0, alignment=Qt.AlignmentFlag.AlignRight)
        form_layout.addLayout(password_layout)
        #Función del botón de privacidad
        def toggle_privacy():
            is_password_hidden = password.echoMode() == QLineEdit.EchoMode.Password
            password.setEchoMode(
                QLineEdit.EchoMode.Normal if is_password_hidden else QLineEdit.EchoMode.Password
            )
            show_btn.setIcon(show_icon if is_password_hidden else hide_icon)

        show_btn.clicked.connect(toggle_privacy)

        # Componentes de confirmar contraseña
        #Imagen
        confirm_pass_image = QLabel(panel)
        confirm_pass_image.setObjectName("confirm_pass_image")
        confirm_pass_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "verification.svg"
        confirm_pass_pix = QPixmap(str(confirm_pass_path))
        if confirm_pass_pix.isNull():
            raise RuntimeError(f"No se pudo cargar el logo: {confirm_pass_path}")
        confirm_pass_image.setPixmap(
            confirm_pass_pix.scaled(
                QSize(40, 38),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )
        confirm_pass_image.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        #Texto
        confirm_pass_text = QLabel("Confirmar contraseña", panel)
        confirm_pass_text.setObjectName("confirm_pass_text")
        confirm_pass_label_layout = QHBoxLayout()
        confirm_pass_label_layout.setContentsMargins(0, 0, 0, 0)
        confirm_pass_label_layout.setSpacing(12)
        confirm_pass_label_layout.addWidget(confirm_pass_image)
        confirm_pass_label_layout.addWidget(confirm_pass_text)
        confirm_pass_label_layout.addStretch(1)
        form_layout.addLayout(confirm_pass_label_layout)

        #Lineedit
        confirm_password = QLineEdit(panel)
        confirm_password.setObjectName("confirm_password")
        confirm_password.setEchoMode(QLineEdit.EchoMode.Password)
        confirm_password.setFixedHeight(50)

        #Botón de privacidad
        confirm_show_btn = QPushButton("", panel)
        confirm_show_btn.setObjectName("confirm_show_btn")
        confirm_show_btn.setFixedSize(QSize(45, 45))
        confirm_show_btn.setIcon(show_icon)
        confirm_show_btn.setIconSize(QSize(38, 38))
        confirm_password_layout = QGridLayout()
        confirm_password_layout.setContentsMargins(0, 0, 8, 0)
        confirm_password_layout.setSpacing(0)
        confirm_password_layout.addWidget(confirm_password, 0, 0)
        confirm_password_layout.addWidget(confirm_show_btn, 0, 0, alignment=Qt.AlignmentFlag.AlignRight)
        form_layout.addLayout(confirm_password_layout)
        panel_layout.addLayout(form_layout)

        #Función del botón de privacidad
        def toggle_confirm_privacy():
            is_password_hidden = confirm_password.echoMode() == QLineEdit.EchoMode.Password
            confirm_password.setEchoMode(
                QLineEdit.EchoMode.Normal if is_password_hidden else QLineEdit.EchoMode.Password
            )
            confirm_show_btn.setIcon(show_icon if is_password_hidden else hide_icon)

        confirm_show_btn.clicked.connect(toggle_confirm_privacy)

        # Botón de seguir
        button_register = QPushButton("Register", panel)
        button_register.setObjectName("button_register")
        button_register.setDefault(True)
        button_register.setFixedSize(QSize(230, 50))

        #Texto de error (por si sale error)
        err_text = QLabel("", panel)
        err_text.setObjectName("err_text")
        panel_layout.addStretch(1)
        panel_layout.addWidget(button_register, alignment=Qt.AlignmentFlag.AlignHCenter)
        panel_layout.addWidget(err_text, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Función del botón
        def register(name, mail, password, confirm_password, err_text):
            #Componentes
            nombre = name.text().strip()
            correo = mail.text().strip()
            contrasena = password.text().strip()
            confirmar = confirm_password.text().strip()

            #Nombrar los componentes
            self._register_window = window
            self._register_button = button_register
            self._register_error_label = err_text
            button_register.setEnabled(False)

            #Pantalla de carga
            loading_screen = LoadingScreen(self)
            self._loading_screen = loading_screen
            loading_screen.setGeometry(self.rect())
            loading_screen.loading_screen(window)
            loading_screen.show()
            loading_screen.raise_()

            #Creación del componente, el hilo, y ajustar parámetros
            thread = QThread(window)
            worker = RegisterWorker(nombre, correo, contrasena, confirmar)
            worker.moveToThread(thread)
            thread.started.connect(worker.run)
            worker.completed.connect(self._on_register_comp)
            worker.completed.connect(thread.quit)
            worker.completed.connect(worker.deleteLater)
            thread.finished.connect(thread.deleteLater)

            #Crea el componente
            self._register_thread = thread
            self._register_worker = worker
            thread.start()

        button_register.clicked.connect(
            lambda: register(user, mail, password, confirm_password, err_text)
        )

        return self