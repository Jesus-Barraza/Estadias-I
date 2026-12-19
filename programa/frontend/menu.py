#Importaciones
from PySide6.QtCore import(
    QObject,
    QThread,
    Signal,
    Slot,
    QEvent, 
    QSize, 
    QDate,
    Qt,
    QSettings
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
    QSizePolicy,
    QCalendarWidget,
    QScrollArea,
)  # type: ignore[import-not-found]
from PySide6.QtGui import QIcon # type: ignore[import-not-found]
from pathlib import Path
from html import escape as escape_html
from .component.message import Alert, AlertType, AlertAction
from .component.loading import LoadingScreen, LoadingSpinner
from .component.comp_button import CompactIconTextButton
from .component.select_combo import SelectComboBox
from .component.upper_button import HoverIconButton
from .component.themed_icon import themed_icon
from .model.menu_funct import Clientes, Categorias, Licencias
from .extras import Extras

#Función de listas
class SearchWorker(QObject):
    finished = Signal(object)

    #Inicializador
    def __init__(self, interfaz, window, frame, search, num, spinner, thread, worker):
        super().__init__(frame.parentWidget())
        self.interfaz = interfaz
        self.window = window
        self.frame = frame
        self.search = search
        self.num = num

        self.spinner = spinner
        self.thread = thread
        self.worker = worker

    #El slot que ejecuta los resultados
    @Slot(object)
    def show_result(self, result):
        self.frame.removeWidget(self.spinner)
        self.spinner.deleteLater()

        confirm, rows = result

        if not confirm:
            Alert(
                parent=self.window,
                type="Error",
                title="Error al cargar las licencias",
                message=str(rows),
                alert_type=AlertType.ERROR,
                actions=(AlertAction.OK,),
            ).exec()
            return

        self.interfaz.clear_layout(self.frame)
        self.interfaz.lista_licencias(
            self.window, self.frame, self.search, confirm, rows, self.num
        )


class ClientListReceiver(QObject):
    def __init__(self, interfaz, window, frame, search, spinner, thread, worker):
        super().__init__(frame.parentWidget())
        self.interfaz = interfaz
        self.window = window
        self.frame = frame
        self.search = search
        self.spinner = spinner
        self.thread = thread
        self.worker = worker

    @Slot(object)
    def show_result(self, result):
        self.frame.removeWidget(self.spinner)
        self.spinner.deleteLater()

        confirm, clients = result
        if not confirm:
            Alert(
                parent=self.window,
                type="Error",
                title="Error al cargar los clientes",
                message=str(clients),
                alert_type=AlertType.ERROR,
                actions=(AlertAction.OK,),
            ).exec()
            return

        self.interfaz.clear_layout(self.frame)
        self.interfaz.render_clients(
            self.window, self.frame, self.search, confirm, clients
        )

#Función para el resto de funciones
class ActionWorker(QObject):
    finished = Signal(object)

    #Preguntar por los datos
    def __init__(self, function, *args, **kwargs):
        super().__init__()
        self.function = function
        self.args = args
        self.kwargs = kwargs

    #El slot
    @Slot()
    def action(self):
        result = self.function(*self.args, **self.kwargs)
        self.finished.emit(result)

#Función para determinar el modo oscuro
def dark_mode_enabled():
    return QSettings().value("appearance/dark_mode", False, type=bool)

def apply_theme(enabled):
    style_name = "menu_dark.qss" if enabled else "menu.qss"
    return Path(__file__).resolve().parent / "style" / style_name

#Los 3 menús importantes (y configuración)
class Interfaz(QObject):
    def __init__(self, window):
        # Datos de la pantalla y abrir menu principal
        super().__init__()
        window.setWindowTitle("Programa de licencias")
        #window.setMaximumSize(1920, 1080)
        window.setMinimumSize(1280, 720)
        self.dark_mode = dark_mode_enabled()
        self.is_admin = bool(window.property("is_admin"))
        self.on_success = None
        self._delete_loading = None
        self._delete_thread = None
        self._delete_worker = None
        self._delete_window = None
        self._delete_on_success = None
        style_path = apply_theme(self.dark_mode)
        css = style_path.read_text(encoding="utf-8")
        svg_path = Path(__file__).resolve().parent.parent / "resources" / "svg"
        for icon in ("selection_arrow_up.svg", "selection_arrow_down.svg"):
            css = css.replace(
                f"programa/svg/{icon}",
                (svg_path / icon).as_posix(),
            )
        window.setStyleSheet(css)
        self.home(window)

    @Slot(object)
    def cargar_lista_licencias(self, window, frame, search, num):
        #La acción según su documento
        consultas = {
            1: Licencias.lista_licencias,
            2: Licencias.licencias_expiradas,
            3: Licencias.licencias_por_expirar,
        }

        #El objeto de carga
        spinner = LoadingSpinner(frame.parentWidget())
        frame.insertWidget(0, spinner, alignment= Qt.AlignmentFlag.AlignCenter)
        spinner.show()

        #Cadena y el trabajador
        thread = QThread(window)
        worker = ActionWorker(consultas[num])
        receiver = SearchWorker(
            self, window, frame, search, num, spinner, thread, worker
        )

        #Comandos del worker y thread
        worker.moveToThread(thread)
        thread.started.connect(worker.action)
        worker.finished.connect(receiver.show_result)
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        thread.finished.connect(thread.deleteLater)
        thread.finished.connect(receiver.deleteLater)

        #Abro hilo de como unas unicas y diferentes invadieron mi server de minecraft (?
        thread.start()

    def cargar_lista_clientes(self, window, frame, search, query, *args):
        spinner = LoadingSpinner(frame.parentWidget())
        frame.insertWidget(0, spinner, alignment=Qt.AlignmentFlag.AlignCenter)
        spinner.show()

        thread = QThread(window)
        worker = ActionWorker(query, *args)
        receiver = ClientListReceiver(
            self, window, frame, search, spinner, thread, worker
        )

        worker.moveToThread(thread)
        thread.started.connect(worker.action)
        worker.finished.connect(receiver.show_result)
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        thread.finished.connect(thread.deleteLater)
        thread.finished.connect(receiver.deleteLater)
        thread.start()

    def eliminar(self, window, function, on_success=None, *args):
        action = Alert(
            parent=window,
            type="Advertencia",
            title="¿Estás seguro de eliminar?",
            message="Esta acción no se puede deshacer.",
            alert_type=AlertType.WARNING,
            actions=(AlertAction.ACCEPT, AlertAction.CANCEL),
        ).exec()

        if action != AlertAction.ACCEPT:
            return

        loading = LoadingScreen(window)
        loading.setGeometry(window.rect())
        loading.loading_screen(window)
        loading.show()
        loading.raise_()

        thread = QThread(window)
        worker = ActionWorker(function, *args)

        self._delete_loading = loading
        self._delete_thread = thread
        self._delete_worker = worker
        self._delete_window = window
        self._delete_on_success = on_success

        worker.moveToThread(thread)
        thread.started.connect(worker.action)
        worker.finished.connect(self._on_eliminar)
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        thread.finished.connect(thread.deleteLater)
        thread.start()

    @Slot(object)
    def _on_eliminar(self, result):
        loading = self._delete_loading
        self._delete_loading = None
        if loading is not None:
            loading.close()

        window = self._delete_window
        self._delete_window = None

        if isinstance(result, tuple):
            confirm, msg = result
        else:
            confirm = bool(result)
            msg = "La operación se realizó con éxito" if confirm else "No se pudo completar la eliminación"

        if not confirm:
            Alert(
                parent=window,
                type="Error",
                title="Error al eliminar",
                message=str(msg),
                alert_type=AlertType.ERROR,
                actions=(AlertAction.OK,),
            ).exec()
            return

        Alert(
            parent=window,
            type="Información",
            title="Eliminación completada",
            message=str(msg),
            alert_type=AlertType.INFORMATION,
            actions=(AlertAction.OK,),
        ).exec()

        callback = self._delete_on_success
        self._delete_on_success = None
        if callback is not None:
            callback()

    #Parte superior de la pantalla
    def upper(self, window, main, num):
        #Frame vertical para contener y espaciar
        header = QVBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)
        header.setSpacing(7)

        #Frame del diseño del programa
        uppest_frame = QFrame()
        uppest_frame.setObjectName("uppest_frame")

        #Frame de la parte superior del texto: la información personal
        uppest = QHBoxLayout(uppest_frame)
        uppest.setContentsMargins(15, 10, 15, 10)
        uppest.setAlignment(Qt.AlignmentFlag.AlignTop)
        uppest.setSpacing(8)

        #Botón de salida
        exit_button = QPushButton("")
        exit_button.setObjectName("exit_button")
        exit_button.setFixedSize(60, 60)
        exit_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "exit.svg"
        exit_button.setIcon(QIcon(str(exit_path)))
        exit_button.setIconSize(QSize(55, 55))
        uppest.addWidget(exit_button, alignment=Qt.AlignmentFlag.AlignLeft)

        #Función del botón de salida
        def funcion_exit():
            #Importaciones
            from .start import Interface

            #Acciones
            window.setProperty("is_admin", False)
            try:
                window.interface = Interface(window)
            except (OSError, RuntimeError) as error:
                Alert(
                    parent=window,
                    type="Error",
                    title="Error al cerrar sesión",
                    message=f"No se pudo volver al inicio:\n{error}",
                    alert_type=AlertType.ERROR,
                    actions=(AlertAction.OK,),
                ).exec()
        
        exit_button.clicked.connect(funcion_exit)

        #Título de la pantalla
        upper_title = QLabel("Programa de licencias")
        upper_title.setObjectName("h1")
        upper_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        uppest.addStretch(1)
        uppest.addWidget(upper_title, alignment=Qt.AlignmentFlag.AlignCenter)
        uppest.addStretch(1)

        #Botón de categoría
        category_button = QPushButton("")
        category_button.setObjectName("category_button")
        category_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "category.svg"
        category_button.setIcon(themed_icon(category_path, self.dark_mode))
        category_button.setIconSize(QSize(55, 55))
        category_button.setFixedSize(60, 60)
        uppest.addWidget(category_button, alignment=Qt.AlignmentFlag.AlignRight)

        #Función del botón de categoría
        def category():
            Extras(window, "category")

        category_button.clicked.connect(category)

        #Botón de admin
        admin_button = QPushButton("")
        admin_button.setObjectName("admin_button")
        admin_button.setFixedSize(60, 60)
        admin_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "admin.svg"
        admin_button.setIcon(themed_icon(admin_path, self.dark_mode))
        admin_button.setIconSize(QSize(55, 55))
        admin_button.setVisible(self.is_admin)
        uppest.addWidget(admin_button, alignment=Qt.AlignmentFlag.AlignRight)

        #Función del botón de admin
        def admin():
            Extras(window, "admin")

        admin_button.clicked.connect(admin)

        #Botón de configuración
        settings_button = QPushButton("")
        settings_button.setObjectName("settings_button")
        settings_button.setFixedSize(60, 60)
        settings_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "settings.svg"
        settings_button.setIcon(themed_icon(settings_path, self.dark_mode))
        settings_button.setIconSize(QSize(55, 55))
        uppest.addWidget(settings_button, alignment=Qt.AlignmentFlag.AlignRight)
        header.addWidget(uppest_frame)

        #Función del botón de settings
        def config():
            Extras(window, "settings")

        settings_button.clicked.connect(config)

        #Frame de la parte superior: los botones principales
        upper_frame = QHBoxLayout()
        upper_frame.setObjectName("upper_frame")
        upper_frame.setContentsMargins(2, 2, 2, 2)
        upper_frame.setAlignment(Qt.AlignmentFlag.AlignTop)
        upper_frame.setSpacing(5)

        #Botón de home
        home_icon = Path(__file__).resolve().parent.parent / "resources" / "svg" / "home.svg"
        home_white_icon = Path(__file__).resolve().parent.parent / "resources" / "svg" / "home_white.svg"
        home_button = HoverIconButton(
            "Home",
            home_white_icon if self.dark_mode else home_icon,
            home_white_icon if not self.dark_mode else home_icon,
        )
        home_button.setObjectName("home_button")
        if num == 1:
            home_button.setEnabled(False)
        home_button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        home_button.setFixedHeight(100)
        upper_frame.addWidget(home_button, 1)

        #Función del botón de casa
        home_button.clicked.connect(lambda: self.home(window))

        #Botón de clientes
        clients_icon = Path(__file__).resolve().parent.parent / "resources" / "svg" / "clients.svg"
        clients_white_icon = Path(__file__).resolve().parent.parent / "resources" / "svg" / "clients_white.svg"
        clients_button = HoverIconButton(
            "Clientes",
            clients_white_icon if self.dark_mode else clients_icon,
            clients_white_icon if not self.dark_mode else clients_icon,
        )
        clients_button.setObjectName("clients_button")
        if num == 2:
            clients_button.setEnabled(False)
        clients_button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        clients_button.setFixedHeight(100)
        upper_frame.addWidget(clients_button, 1)

        #Funciones del botón de clientes
        clients_button.clicked.connect(lambda: self.clients(window))

        #Botón de Licencias
        licences_icon = Path(__file__).resolve().parent.parent / "resources" / "svg" / "Licenses.svg"
        licences_white_icon = Path(__file__).resolve().parent.parent / "resources" / "svg" / "licenses_white.svg"
        licences_button = HoverIconButton(
            "Licencias",
            licences_white_icon if self.dark_mode else licences_icon,
            licences_white_icon if not self.dark_mode else licences_icon,
        )
        licences_button.setObjectName("licences_button")
        if num == 3:
            licences_button.setEnabled(False)
        licences_button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        licences_button.setFixedHeight(100)
        upper_frame.addWidget(licences_button, 1)

        #Funciones del botón de licencias
        licences_button.clicked.connect(lambda: self.licences(window))

        header.addLayout(upper_frame)
        main.addLayout(header)

    def lista_licencias(self, window, frame, search, confirm, list, num):
        #Función para refrescar listas
        def refresh_licenses():
            match num:
                case 1:
                    confirm, list = Licencias.lista_licencias()
                case 2:
                    confirm, list = Licencias.licencias_expiradas()
                case 3:
                    confirm, list = Licencias.licencias_por_expirar()
            if search is not None:
                search.clear()
            self.clear_layout(frame)
            self.cargar_lista_licencias(window, frame, search, num)

        if confirm and list:
            #Ciclo (creo que así funciona)
            for i in range(0, len(list)):
                #Contenedor de filas
                row = QHBoxLayout()
                row.setSpacing(15)

                #Creación de los componentes
                #Widget de las licencias
                card = QWidget()
                card.setObjectName("card")
                card.setFixedHeight(110)

                #Frame que contiene la licencia
                ind_frame = QHBoxLayout(card)
                ind_frame.setContentsMargins(10, 5, 10, 5)
                ind_frame.setSpacing(15)

                #Frame de los textos
                info = QVBoxLayout()
                info.setContentsMargins(0, 0, 0, 0)
                info.setSpacing(6)

                #Texto superior de la licencia
                lic_text = QLabel(f"Licencia {list[i][1]} {list[i][2]}")
                lic_text.setObjectName("p1")
                info.addWidget(lic_text, alignment=Qt.AlignmentFlag.AlignLeft)

                #Texto inferior del nombre
                cli_text = QLabel(list[i][3])
                cli_text.setObjectName("p2")
                info.addWidget(cli_text, alignment=Qt.AlignmentFlag.AlignLeft)

                #Fecha de caducidad
                cad_text = QLabel(list[i][4])
                cad_text.setObjectName("p3")
                cad_text.setAlignment(Qt.AlignmentFlag.AlignVCenter)

                #Layout para las acciones de los botones
                action = QHBoxLayout()
                action.setSpacing(12)

                #Botón de actualizar
                update_btn = CompactIconTextButton()
                update_btn.setText("Actualizar")
                update_btn.setObjectName("update_btn")
                update_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "update.svg"
                update_btn.setIcon(QIcon(str(update_path)))
                update_btn.setIconSize(QSize(50, 50))
                update_btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
                action.addWidget(update_btn, alignment=Qt.AlignmentFlag.AlignRight)

                #Función de actualizar
                def update(ide):
                    self.show_subscreen(
                        window, lambda screen: screen.actualizarLic(window, ide, on_success=refresh_licenses), (910, 683), (1365, 1025)
                    )

                update_btn.clicked.connect(
                    lambda _checked=False, lic_id=list[i][0]: update(lic_id)
                )

                #Botón de modificar
                modify_btn = CompactIconTextButton()
                modify_btn.setText("Editar")
                modify_btn.setObjectName("modify_btn")
                modify_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "modify.svg"
                modify_btn.setIcon(QIcon(str(modify_path)))
                modify_btn.setIconSize(QSize(50, 50))
                modify_btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
                action.addWidget(modify_btn, alignment=Qt.AlignmentFlag.AlignRight)

                #Función de modificar
                def modify(lic_id):
                    self.show_subscreen(
                        window,
                        lambda screen: screen.modificarLic(window, lic_id, on_success=refresh_licenses),
                        (910, 683),
                        (1365, 1025),
                    )

                modify_btn.clicked.connect(
                    lambda _checked=False, lic_id=list[i][0]: modify(lic_id)
                )

                #botón de borrar
                delete_btn = CompactIconTextButton()
                delete_btn.setText("Borrar")
                delete_btn.setObjectName("delete_btn")
                delete_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "trash_can.svg"
                delete_btn.setIcon(QIcon(str(delete_path)))
                delete_btn.setIconSize(QSize(50, 50))
                delete_btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
                action.addWidget(delete_btn, alignment=Qt.AlignmentFlag.AlignRight)

                #Función de actualizar
                def delete(ide):
                    self.eliminar(
                        window,
                        Licencias.eliminar_licencia,
                        refresh_licenses,
                        ide,
                    )

                delete_btn.clicked.connect(
                    lambda _checked=False, lic_id=list[i][0]: delete(lic_id)
                )

                #Agregar los layouts y todo lo demás
                ind_frame.addLayout(info, 1)
                ind_frame.addWidget(cad_text)
                ind_frame.addLayout(action)
                row.addWidget(card, 1)
                frame.addLayout(row)
        else:
            message = (
                "No se encontraron licencias"
                if confirm
                else str(list)
            )
            not_text = QLabel(message)
            not_text.setObjectName("p3")
            frame.addWidget(not_text)

    def clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            child_layout = item.layout()

            if widget is not None:
                widget.deleteLater()
            elif child_layout is not None:
                self.clear_layout(child_layout)
                child_layout.deleteLater()

    def render_clients(self, window, frame, search, confirm, clients):
        #Por si hay un error
        if not confirm:
            message = QLabel(str(clients))
            message.setObjectName("p3")
            frame.addWidget(message)
            return

        #Por si no encontró nada
        if not clients:
            message = QLabel("No se encontraron clientes")
            message.setObjectName("p3")
            frame.addWidget(message)
            return

        #Función para refrescar clientes (eso sirve para más tarde)
        def refresh_clients():
            search.clear()  
            self.cargar_listas(
                window, frame, search, Clientes.lista_clientes
            )

        
        for client in clients:
            row_clients = QHBoxLayout()
            row_clients.setSpacing(15)

            card_clients = QWidget()
            card_clients.setObjectName("card")
            card_clients.setFixedHeight(110)

            ind_clients_frame = QHBoxLayout(card_clients)
            ind_clients_frame.setContentsMargins(10, 5, 10, 5)

            clients_lic_text = QLabel(client[1])
            clients_lic_text.setObjectName("p1")
            ind_clients_frame.addWidget(
                clients_lic_text, 1, alignment=Qt.AlignmentFlag.AlignLeft
            )

            action_clients = QHBoxLayout()
            action_clients.setContentsMargins(0, 0, 0, 0)
            action_clients.setSpacing(12)

            update_btn = CompactIconTextButton()
            update_btn.setText("Ver")
            update_btn.setObjectName("see_btn")
            update_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "eye_white.svg"
            update_btn.setIcon(QIcon(str(update_path)))
            update_btn.setIconSize(QSize(50, 50))
            update_btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
            action_clients.addWidget(update_btn)

            def see(cli_uuid):
                self.show_subscreen(
                    window,
                    lambda screen: screen.verCliente(cli_uuid),
                    (910, 683),
                    (1365, 1025),
                )

            update_btn.clicked.connect(
                lambda _checked=False, cli_uuid=client[0]: see(cli_uuid)
            )

            modify_btn = CompactIconTextButton()
            modify_btn.setText("Editar")
            modify_btn.setObjectName("modify_btn")
            modify_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "modify.svg"
            modify_btn.setIcon(QIcon(str(modify_path)))
            modify_btn.setIconSize(QSize(50, 50))
            modify_btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
            action_clients.addWidget(modify_btn)

            def modify(cli_uuid):
                self.show_subscreen(
                    window, lambda screen: screen.modificarCliente(window, cli_uuid, on_success=refresh_clients), (910, 683), (1365, 1025)
                )

            modify_btn.clicked.connect(
                lambda _checked=False, cli_uuid=client[0]: modify(cli_uuid))

            delete_btn = CompactIconTextButton()
            delete_btn.setText("Borrar")
            delete_btn.setObjectName("delete_btn")
            delete_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "trash_can.svg"
            delete_btn.setIcon(QIcon(str(delete_path)))
            delete_btn.setIconSize(QSize(50, 50))
            delete_btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
            action_clients.addWidget(delete_btn)

            def delete(uuid):
                self.eliminar(
                    window,
                    Clientes.eliminar_cliente,
                    refresh_clients,
                    uuid,
                )

            delete_btn.clicked.connect(
                lambda _checked=False, cli_uuid=client[0]: delete(cli_uuid)
            )

            ind_clients_frame.addLayout(action_clients)
            row_clients.addWidget(card_clients, 1)
            frame.addLayout(row_clients)

    #Ventana de home
    def home (self, window):
        #Widget central
        central_widget = QWidget()
        central_widget.setObjectName("main_widget")
        window.setCentralWidget(central_widget)

        #Layout origen
        main = QVBoxLayout(central_widget)
        main.setObjectName("main")
        main.setContentsMargins(0, 0, 0, 0)
        main.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        #Frame principal
        panel = QFrame(central_widget)
        panel.setObjectName("main_panel")
        panel.setMaximumSize(1280, 870)
        panel.setMinimumSize(850, 580)
        self.panel = panel

        #Frame superior (1)
        self.upper(window, main, 1)

        #Licencias por expirar
        #Título
        title_exp = QLabel("Licencias por expirar")
        title_exp.setObjectName("h2")
        title_exp.setContentsMargins(35, 0, 0, 0)
        main.addWidget(title_exp, alignment=Qt.AlignmentFlag.AlignLeft)

        #Frame desplazable que contiene las licencias
        exp_scroll = QScrollArea()
        exp_scroll.setObjectName("scroller")
        exp_scroll.setWidgetResizable(True)
        exp_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        exp_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        exp_scroll.setFrameShape(QFrame.Shape.NoFrame)
        exp_scroll.setFixedHeight(200)

        #Contenido del frame
        exp_content = QWidget()
        exp_content.setObjectName("secondary_frame")

        #Frame del contenido del scroll
        exp_frame = QVBoxLayout()
        exp_frame.setContentsMargins(15, 8, 15, 8)
        exp_frame.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        exp_frame.setSpacing(18)

        #Contenedor secundario de datos
        exp_content.setLayout(exp_frame)
        exp_scroll.setWidget(exp_content)
        
        #Lista de licencias por expirar
        self.cargar_lista_licencias(window, exp_frame, None, 3)

        #Layout del scroll (para separarlo de las paredes)
        exp_scroll_layout = QHBoxLayout()
        exp_scroll_layout.setContentsMargins(35, 0, 35, 0)
        exp_scroll_layout.addWidget(exp_scroll)
        main.addLayout(exp_scroll_layout)
                
        #Licencias expiradas
        #Título
        title_alr = QLabel("Licencias expiradas")
        title_alr.setObjectName("h2")
        title_alr.setContentsMargins(35, 0, 0, 0)
        main.addWidget(title_alr, alignment=Qt.AlignmentFlag.AlignLeft)

        #Frame desplazable que contiene las licencias
        alr_scroll = QScrollArea()
        alr_scroll.setObjectName("scroller")
        alr_scroll.setWidgetResizable(True)
        alr_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        alr_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        alr_scroll.setFrameShape(QFrame.Shape.NoFrame)
        alr_scroll.setFixedHeight(200)

        #Frame contenedor del contenido
        alr_content = QWidget()
        alr_content.setObjectName("secondary_frame")

        #Layout para licencias en general
        alr_frame = QVBoxLayout()
        alr_frame.setContentsMargins(15, 10, 15, 10)
        alr_frame.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        alr_content.setLayout(alr_frame)
        alr_scroll.setWidget(alr_content)

        #Layout del scroll (para separarlo de las paredes)
        alr_scroll_layout = QHBoxLayout()
        alr_scroll_layout.setContentsMargins(35, 0, 35, 20)
        alr_scroll_layout.addWidget(alr_scroll)
        main.addLayout(alr_scroll_layout)

        #Lista de licencias expiradas (WIP)
        self.cargar_lista_licencias(window, alr_frame, None, 2)


    def clients(self, window):
        #Widget central
        central_widget = QWidget()
        central_widget.setObjectName("main_widget")
        window.setCentralWidget(central_widget)

        #Función para refrescar clientes (eso sirve para más tarde)
        def refresh_clients():
            search.clear()  # La lista se vuelve a mostrar sin filtro.
            self.cargar_lista_clientes(
                window, clients_frame, search, Clientes.lista_clientes
            )

        #Frame origen
        main = QVBoxLayout(central_widget)
        main.setObjectName("main")
        main.setContentsMargins(0, 0, 0, 0)
        main.setAlignment(Qt.AlignmentFlag.AlignTop)

        #Frame superior (2)
        self.upper(window, main, 2)

        #Layout de la parte superior de la página
        up_frame = QHBoxLayout()
        up_frame.setContentsMargins(35, 0, 35, 0)
        up_frame.setAlignment(Qt.AlignmentFlag.AlignTop)
        main.addLayout(up_frame)

        #Título
        clients_title = QLabel("Lista de clientes")
        clients_title.setObjectName("h2")
        up_frame.addWidget(clients_title, alignment=Qt.AlignmentFlag.AlignLeft)

        #Botón de agregar clientes
        add_clients_btn = CompactIconTextButton()
        add_clients_btn.setText("Agregar")
        add_clients_btn.setObjectName("create")
        add_clients_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "add_client.svg"
        add_clients_btn.setIcon(QIcon(str(add_clients_path)))
        add_clients_btn.setIconSize(QSize(50, 50))
        add_clients_btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        up_frame.addWidget(add_clients_btn, alignment=Qt.AlignmentFlag.AlignRight)

        #Función del botón de agregar clientes
        def add():
            self.show_subscreen(
                window, lambda screen: screen.crearCliente(window, on_success=refresh_clients), (910, 683), (1365, 1025)
            )

        add_clients_btn.clicked.connect(lambda: add())

        #Barra de búsqueda
        #Layout del buscador
        search_layout = QGridLayout()
        search_layout.setContentsMargins(0, 0, 8, 15)
        search_layout.setSpacing(0)

        #LineEdit
        search = QLineEdit()
        search.setObjectName("search")
        search.setPlaceholderText("Buscar")
        search.setFixedHeight(60)
        search.setFixedWidth(450)
        search_layout.addWidget(search, 0, 0)

        #Botón de buscar
        search_btn = QPushButton()
        search_btn.setObjectName("search_btn")
        search_btn.setFixedSize(QSize(55, 55))
        search_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "search.svg"
        search_btn.setIcon(QIcon(str(search_path)))
        search_btn.setIconSize(QSize(50, 50))
        search_layout.addWidget(search_btn, 0, 0, alignment=Qt.AlignmentFlag.AlignRight)

        #Función del botón de buscar
        def search_client(_checked=False):
            self.cargar_lista_clientes(
                window,
                clients_frame,
                search,
                Clientes.buscar_clientes,
                search.text().strip(),
            )

        search_btn.clicked.connect(search_client)
        search.returnPressed.connect(search_client)

        #Añadir el item de búsqueda
        up_frame.addLayout(search_layout)

        #Frame desplazable que contiene los clientes
        clients_scroll = QScrollArea()
        clients_scroll.setObjectName("scroller")
        clients_scroll.setWidgetResizable(True)
        clients_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        clients_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        clients_scroll.setFrameShape(QFrame.Shape.NoFrame)

        #Widget de contención
        clients_content = QWidget()
        clients_content.setObjectName("secondary_frame")

        #Layout de los clientes (dentro del scroll)
        clients_frame = QVBoxLayout(clients_content)
        clients_frame.setObjectName("secondary_frame")
        clients_frame.setContentsMargins(10, 10, 10, 10)
        clients_frame.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        clients_scroll.setWidget(clients_content)

        #Frame del layout de clientes para que esté separado de las paredes
        clients_scroll_frame = QHBoxLayout()
        clients_scroll_frame.setContentsMargins(35, 0, 35, 20)
        clients_scroll_frame.addWidget(clients_scroll)

        main.addLayout(clients_scroll_frame, 1)

        self.cargar_lista_clientes(
            window, clients_frame, search, Clientes.lista_clientes
        )


    def licences(self, window):
        #Widget central
        central_widget = QWidget()
        central_widget.setObjectName("main_widget")
        window.setCentralWidget(central_widget)

        #Frame origen
        main = QVBoxLayout(central_widget)
        main.setObjectName("main")
        main.setContentsMargins(0, 0, 0, 0)
        main.setAlignment(Qt.AlignmentFlag.AlignTop)

        #Frame superior (3)
        self.upper(window, main, 3)
        #Layout de la parte superior de la página
        up_frame = QHBoxLayout()
        up_frame.setContentsMargins(35, 0, 35, 0)
        up_frame.setAlignment(Qt.AlignmentFlag.AlignTop)
        main.addLayout(up_frame)

        #Título
        licenses_title = QLabel("Lista de licencias")
        licenses_title.setObjectName("h2")
        up_frame.addWidget(licenses_title, alignment=Qt.AlignmentFlag.AlignLeft)

        #Botón de agregar clientes
        add_licenses_btn = CompactIconTextButton()
        add_licenses_btn.setText("Agregar")
        add_licenses_btn.setObjectName("create")
        add_licenses_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "add_licence.svg"
        add_licenses_btn.setIcon(QIcon(str(add_licenses_path)))
        add_licenses_btn.setIconSize(QSize(50, 50))
        add_licenses_btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        up_frame.addWidget(add_licenses_btn, alignment=Qt.AlignmentFlag.AlignRight)

        #Función del botón de agregar clientes
        def add_lic():
            self.show_subscreen(
                window,
                lambda screen: screen.crearLicPt1(
                    window,
                    on_success=refresh_licenses,
                ),
                (910, 683),
                (1365, 1025),
            )

        #Barra de búsqueda
        #Layout del buscador
        search_layout = QGridLayout()
        search_layout.setContentsMargins(0, 0, 8, 15)
        search_layout.setSpacing(0)

        #LineEdit
        search = QLineEdit()
        search.setObjectName("search")
        search.setPlaceholderText("Buscar")
        search.setFixedHeight(60)
        search.setFixedWidth(450)
        search_layout.addWidget(search, 0, 0)

        #Botón de buscar
        search_btn = QPushButton()
        search_btn.setObjectName("search_btn")
        search_btn.setFixedSize(QSize(55, 55))
        search_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "search.svg"
        search_btn.setIcon(QIcon(str(search_path)))
        search_btn.setIconSize(QSize(50, 50))
        search_layout.addWidget(search_btn, 0, 0, alignment=Qt.AlignmentFlag.AlignRight)

        #Función del botón de buscar
        def search_licenses(_checked=False):
            self.clear_layout(licenses_frame)
            self.cargar_lista_licencias(window, licenses_frame, search, 1)

        search_btn.clicked.connect(search_licenses)
        search.returnPressed.connect(search_licenses)

        #Añadir el item de búsqueda
        up_frame.addLayout(search_layout)

        #Frame desplazable que contiene las licencias
        licenses_scroll = QScrollArea()
        licenses_scroll.setObjectName("scroller")
        licenses_scroll.setWidgetResizable(True)
        licenses_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        licenses_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        licenses_scroll.setFrameShape(QFrame.Shape.NoFrame)

        #Frame secundario de licencias
        licenses_content = QWidget()
        licenses_content.setObjectName("secondary_frame")

        #Layout que acomoda las licencias en vertical
        licenses_frame = QVBoxLayout(licenses_content)
        licenses_frame.setObjectName("secondary_frame")
        licenses_frame.setContentsMargins(10, 10, 10, 10)
        licenses_frame.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        licenses_scroll.setWidget(licenses_content)

        #Frame del scroll para separarlo de las paredes
        licenses_scroll_layout = QHBoxLayout()
        licenses_scroll_layout.setContentsMargins(35, 0, 35, 20)
        licenses_scroll_layout.addWidget(licenses_scroll)

        main.addLayout(licenses_scroll_layout, 1)

        def refresh_licenses():
            search.clear()
            self.clear_layout(licenses_frame)
            self.cargar_lista_licencias(
                window, licenses_frame, search, 1
            )

        add_licenses_btn.clicked.connect(add_lic)
        refresh_licenses()


    #Subventana
    def show_subscreen(self, parent_window, build_screen, min_size, max_size):
        screen = Subpantalla(parent_window, min_size, max_size)
        build_screen(screen)
        screen.setGeometry(parent_window.rect())
        screen.show()
        screen.raise_()
        return screen

class Subpantalla(QWidget):
    def __init__(self, parent, min_size, max_size):
        super().__init__(parent)
        self.setObjectName("subscreenOverlay")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        self.min_size = min_size
        self.max_size = max_size
        self._add_license_on_success = None
        self._add_license_thread = None
        self._add_license_worker = None
        self._add_client_thread = None
        self._add_client_worker = None
        self._license_step_loading = None
        self._license_step_thread = None
        self._license_step_worker = None
        self._license_step_button = None
        self._license_step_window = None
        self._license_step_on_success = None
        self._license_step_data = None
        self._license_action = None
        self._client_action = None
        self._add_client_on_success = None

        self.overlay_layout = QVBoxLayout(self)
        self.overlay_layout.setContentsMargins(0, 0, 0, 0)
        self.overlay_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        parent.installEventFilter(self)

    #Evento del proyecto
    def eventFilter(self, watched, event):
        if watched is self.parentWidget() and event.type() == QEvent.Type.Resize:
            self.setGeometry(watched.rect())
        return super().eventFilter(watched, event)

    #Panel
    def add_panel(self, panel):
        panel.setMinimumSize(*self.min_size)
        panel.setMaximumSize(*self.max_size)
        self.overlay_layout.addWidget(panel, alignment=Qt.AlignmentFlag.AlignCenter)

    @Slot(object)
    def _on_client_details_loaded(self, result):
        #Resultados de la búsqueda
        confirm, cliente, licencias = result

        #Condición de borrar el spinner
        self._client_spinner.hide()
        self._client_spinner.deleteLater()

        loading = self._client_loading
        self._client_loading = None
        if loading is not None:
            loading.close()

        #Pantalla de error
        if not confirm:
            error = cliente if isinstance(cliente, str) else licencias
            Alert(
                parent=self,
                type="Error",
                title="Error al cargar el cliente",
                message=str(error),
                alert_type=AlertType.ERROR,
                actions=(AlertAction.OK,),
            ).exec()
            return

        #Colocar textos
        self._client_name.setText(cliente[1])
        self._client_mail.setText(cliente[2] or "")
        self._client_phone.setText(cliente[3] or "")
        self.lista_licencias(cliente, licencias, self._client_license_frame)

    @Slot(object)
    def _on_license_step_completed(self, result):
        loading = self._license_step_loading
        self._license_step_loading = None
        if loading is not None:
            loading.close()

        if self._license_step_button is not None:
            self._license_step_button.setEnabled(True)

        verify, message = result
        if not verify:
            Alert(
                parent=self,
                type="Error",
                title="Error al crear",
                message=str(message),
                alert_type=AlertType.ERROR,
                actions=(AlertAction.OK,),
            ).exec()
            return

        window = self._license_step_window
        on_success = self._license_step_on_success
        client, category, email, password = self._license_step_data

        self.show_subscreen(
            lambda screen: screen.crearLicPt2(
                window,
                client,
                category,
                email,
                password,
                on_success=on_success,
            ),
            (910, 683),
            (1365, 1025),
        )
        self.close()

    @Slot(object)
    def _on_license_action(self, result):
        confirm, msg = result

        #Pantalla de carga
        loading = self._client_loading
        self._client_loading = None
        if loading is not None:
            loading.close()

        #Textos de categoría
        action = self._license_action or "operación"
        self._license_action = None
        action_labels = {
            "crear": ("crear", "creación"),
            "actualizar": ("actualizar", "actualización"),
            "modificar": ("modificar", "modificación"),
        }
        action_verb, action_noun = action_labels.get(
            action,
            (action, action),
        )

        #Pantalla de error
        if not confirm:
            Alert(
                parent=self,
                type="Error",
                title=f"Error al {action_verb}",
                message=str(msg),
                alert_type=AlertType.ERROR,
                actions=(AlertAction.OK,),
            ).exec()
            return

        #Pantalla de confirmación
        Alert(
            parent=self,
            type="Información",
            title=f"Información de {action_noun}",
            message=str(msg),
            alert_type=AlertType.INFORMATION,
            actions=(AlertAction.OK,),
        ).exec()

        #Acciones finales
        self.close()
        if self._add_license_on_success is not None:
            callback = self._add_license_on_success
            self._add_license_on_success = None
            callback()

    @Slot(object)
    def _on_client_action(self, result):
        #Desencapsular los resultados
        confirm, msg = result

        #Pantalla de carga
        loading = self._client_loading
        self._client_loading = None
        if loading is not None:
            loading.close()

        #Nombre de las acciones de cliente
        action = self._client_action or "operación"
        self._client_action = None
        action_labels = {
            "crear": ("crear", "creación"),
            "modificar": ("modificar", "modificación"),
        }
        action_verb, action_noun = action_labels.get(
            action,
            (action, action),
        )

        #Pantalla de error
        if not confirm:
            Alert(
                parent=self,
                type="Error",
                title=f"Error al {action_verb}",
                message=str(msg),
                alert_type=AlertType.ERROR,
                actions=(AlertAction.OK,),
            ).exec()
            return

        #Pantalla de confirmación
        Alert(
            parent=self,
            type="Información",
            title=f"Información de {action_noun}",
            message=str(msg),
            alert_type=AlertType.INFORMATION,
            actions=(AlertAction.OK,),
        ).exec()

        #Acciones finales
        self.close()
        if self._add_client_on_success is not None:
            callback = self._add_client_on_success
            self._add_client_on_success = None
            callback()

    def lista_licencias(self, cliente, licencias, frame):
        window = self.parentWidget()

        def refresh_client_details():
            self.show_subscreen(
                lambda screen: screen.verCliente(cliente[0]),
                (910, 683),
                (1365, 1025),
            )
            self.close()

        if not licencias:
            message = QLabel("No hay licencias registradas")
            message.setObjectName("p3")
            frame.addWidget(message)
            return

        for licencia in licencias:
            row_licenses = QHBoxLayout()
            row_licenses.setSpacing(15)

            card_licenses = QWidget()
            card_licenses.setObjectName("card")
            ind_licenses_frame = QHBoxLayout(card_licenses)
            ind_licenses_frame.setContentsMargins(10, 5, 10, 5)
            ind_licenses_frame.setSpacing(15)

            info_licenses = QVBoxLayout()
            info_licenses.setContentsMargins(0, 0, 0, 0)
            info_licenses.setSpacing(6)

            licenses_lic_text = QLabel(f"Licencia {licencia[0]} {licencia[1]}")
            licenses_lic_text.setObjectName("p1")
            info_licenses.addWidget(
                licenses_lic_text, alignment=Qt.AlignmentFlag.AlignLeft
            )

            licenses_cli_text = QLabel(cliente[1])
            licenses_cli_text.setObjectName("p2")
            info_licenses.addWidget(
                licenses_cli_text, alignment=Qt.AlignmentFlag.AlignLeft
            )

            licenses_exp_text = QLabel(licencia[3])
            licenses_exp_text.setObjectName("p3")
            licenses_exp_text.setAlignment(Qt.AlignmentFlag.AlignVCenter)

            action_licenses = QHBoxLayout()
            action_licenses.setSpacing(12)

            update_btn = CompactIconTextButton()
            update_btn.setText("Actualizar")
            update_btn.setObjectName("update_btn")
            update_path = (
                Path(__file__).resolve().parent.parent
                / "resources"
                / "svg"
                / "update.svg"
            )
            update_btn.setIcon(QIcon(str(update_path)))
            update_btn.setIconSize(QSize(50, 50))
            update_btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
            action_licenses.addWidget(update_btn, alignment=Qt.AlignmentFlag.AlignRight)

            def update(lic_id):
                self.show_subscreen(
                    lambda screen: screen.actualizarLic(
                        window,
                        lic_id,
                        on_success=refresh_client_details,
                    ),
                    (910, 683),
                    (1365, 1025),
                )

            update_btn.clicked.connect(
                lambda _checked=False, lic_id=licencia[2]: update(lic_id)
            )

            modify_btn = CompactIconTextButton()
            modify_btn.setText("Editar")
            modify_btn.setObjectName("modify_btn")
            modify_path = (
                Path(__file__).resolve().parent.parent
                / "resources"
                / "svg"
                / "modify.svg"
            )
            modify_btn.setIcon(QIcon(str(modify_path)))
            modify_btn.setIconSize(QSize(50, 50))
            modify_btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
            action_licenses.addWidget(modify_btn, alignment=Qt.AlignmentFlag.AlignRight)

            def modify(lic_id):
                self.show_subscreen(
                    lambda screen: screen.modificarLic(
                        window,
                        lic_id,
                        on_success=refresh_client_details,
                    ),
                    (910, 683),
                    (1365, 1025),
                )

            modify_btn.clicked.connect(
                lambda _checked=False, lic_id=licencia[2]: modify(lic_id)
            )

            delete_btn = CompactIconTextButton()
            delete_btn.setText("Borrar")
            delete_btn.setObjectName("delete_btn")
            delete_path = (
                Path(__file__).resolve().parent.parent
                / "resources"
                / "svg"
                / "trash_can.svg"
            )
            delete_btn.setIcon(QIcon(str(delete_path)))
            delete_btn.setIconSize(QSize(50, 50))
            delete_btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
            action_licenses.addWidget(delete_btn, alignment=Qt.AlignmentFlag.AlignRight)

            def delete(lic_id):
                self.eliminar(
                    window,
                    Licencias.eliminar_licencia,
                    refresh_client_details,
                    lic_id,
                )

            delete_btn.clicked.connect(
                lambda _checked=False, lic_id=licencia[2]: delete(lic_id)
            )

            ind_licenses_frame.addLayout(info_licenses, 1)
            ind_licenses_frame.addWidget(licenses_exp_text)
            ind_licenses_frame.addLayout(action_licenses)
            row_licenses.addWidget(card_licenses, 1)
            frame.addLayout(row_licenses)

    def cargar_clientes(self, combo):
        confirm, clientes = Clientes.select_clientes()
        if confirm:
            for cli_uuid, cli_name in clientes:
                combo.addItem(cli_name, cli_uuid)
        combo.setCurrentIndex(-1)

    def cargar_categoria(self, combo):
        confirm, categories = Categorias.select_categoria()
        if confirm:
            for cat_id, cat_name, cat_type in categories:
                combo.addItem((cat_name + " " + cat_type), cat_id)
        combo.setCurrentIndex(-1)

    #Abrir otra subpantalla
    def show_subscreen(self, build_screen, min_size, max_size):
        parent = self.parentWidget()
        screen = Subpantalla(parent, min_size, max_size)
        build_screen(screen)
        screen.setGeometry(parent.rect())
        screen.show()
        screen.raise_()
        return screen

    #El calendario
    def calendario (self, al_seleccionar):
        # Configuración de la pantalla
        self.setWindowTitle("Selección de calendario")

        #Frame que muestra los datos
        panel = QFrame(self)
        panel.setObjectName("calendarSubPanel")
        self.add_panel(panel)

        #Layout del calendario
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(0, 0, 0, 0)

        #El calendario
        calendar = QCalendarWidget()
        calendar.setObjectName("calendar")
        calendar.setGridVisible(True)
        calendar.setSelectedDate(QDate.currentDate())
        panel_layout.addWidget(calendar)

        #Acción del calendario
        selection_handled = False

        def action_calendar(fecha):
            nonlocal selection_handled
            if selection_handled:
                return
            selection_handled = True
            al_seleccionar(fecha)
            self.close()

        calendar.selectionChanged.connect(
            lambda: action_calendar(calendar.selectedDate())
        )
        calendar.clicked.connect(action_calendar)

    #Crear licencia parte 1
    def crearLicPt1 (self, window, on_success=None):
        # Configuración de la pantalla
        self.setWindowTitle("Crear licencia")

        #Frame que muestra los datos
        panel = QFrame(self)
        panel.setObjectName("createPanel")
        self.add_panel(panel)

        #Layout del panel
        panel_layout = QGridLayout(panel)
        panel_layout.setContentsMargins(20, 18, 20, 28)
        panel_layout.setSpacing(5)

        #Título
        create_lic_t1 = QLabel("Crear una licencia")
        create_lic_t1.setObjectName("t1")
        panel_layout.addWidget(create_lic_t1, 0, 0, 1, 2, alignment=Qt.AlignmentFlag.AlignCenter)

        #Dueño de la licencia
        #Texto
        owner_text = QLabel("Dueño")
        owner_text.setObjectName("l2")
        panel_layout.addWidget(owner_text, 1, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #Contenedor de texto
        owner = SelectComboBox()
        owner.setPlaceholderText("Selecciona un dueño")
        owner.setObjectName("select")
        owner.setFixedWidth(475)
        owner.setFixedHeight(50)
        panel_layout.addWidget(owner, 1, 1, alignment=Qt.AlignmentFlag.AlignRight)

        self.cargar_clientes(owner)

        #Categoría de la licencia
        #Texto
        cate_text = QLabel("Categoría")
        cate_text.setObjectName("l2")
        panel_layout.addWidget(cate_text, 2, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #Contenedor de texto
        category = SelectComboBox()
        category.setPlaceholderText("Selecciona una categoría")
        category.setObjectName("select")
        category.setFixedWidth(475)
        category.setFixedHeight(50)
        panel_layout.addWidget(category, 2, 1, alignment=Qt.AlignmentFlag.AlignRight)

        self.cargar_categoria(category)

        #Correo de la licencia
        #Texto
        mail_text = QLabel("Correo de la cuenta")
        mail_text.setObjectName("l2")
        panel_layout.addWidget(mail_text, 3, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        mail = QLineEdit()
        mail.setObjectName("addedit")
        mail.setPlaceholderText("correo@example.com")
        mail.setFixedHeight(50)
        mail.setFixedWidth(475)
        panel_layout.addWidget(mail, 3, 1, alignment=Qt.AlignmentFlag.AlignRight)

        #Contraseña de la licencia
        #Texto
        pass_text = QLabel("Contraseña de la cuenta")
        pass_text.setObjectName("l2")
        panel_layout.addWidget(pass_text, 4, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        password = QLineEdit()
        password.setObjectName("addedit")
        password.setPlaceholderText("••••••••")
        password.setFixedHeight(50)
        password.setFixedWidth(475)
        password.setTextMargins(0, 0, 50, 0)
        password.setEchoMode(QLineEdit.EchoMode.Password)

        #Botón de privacidad
        show_btn = QPushButton(panel)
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
        password_layout.setContentsMargins(0, 0, 0, 0)
        password_layout.setSpacing(0)
        password_layout.addWidget(password, 0, 0)
        password_layout.addWidget(
            show_btn,
            0,
            0,
            alignment=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
        )
        panel_layout.addLayout(password_layout, 4, 1, alignment=Qt.AlignmentFlag.AlignRight)
        show_btn.raise_()

        #Función del botón de privacidad
        def toggle_privacy():
            is_password_hidden = password.echoMode() == QLineEdit.EchoMode.Password
            password.setEchoMode(
                QLineEdit.EchoMode.Normal if is_password_hidden else QLineEdit.EchoMode.Password
            )
            show_btn.setIcon(show_icon if is_password_hidden else hide_icon)

        show_btn.clicked.connect(toggle_privacy)

        #Layout para los botones
        action = QHBoxLayout()
        action.setContentsMargins(0, 0, 0, 0)
        action.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        action.setSpacing(20)

        #Botón de cancelar
        cancel = QPushButton("Cancelar")
        cancel.setObjectName("cancel_btn")
        cancel.setFixedSize(QSize(400, 80))
        action.addWidget(cancel, alignment=(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom))

        #Función del botón de cancelar
        cancel.clicked.connect(lambda: self.close())

        #Botón de seguir
        after = QPushButton("Siguiente")
        after.setObjectName("create_btn")
        after.setFixedSize(QSize(400, 80))
        action.addWidget(after, alignment=(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom))

        #Función del botón de seguir
        def conexion(uuid, id, mail, passw):
            client = uuid.currentData()
            category = id.currentData()
            email = mail.text().strip()
            password = passw.text().strip()

            loading_screen = LoadingScreen(self)
            loading_screen.setGeometry(self.rect())
            loading_screen.loading_screen(window)
            loading_screen.show()
            loading_screen.raise_()
            after.setEnabled(False)

            self._license_step_loading = loading_screen
            self._license_step_button = after
            self._license_step_window = window
            self._license_step_on_success = on_success
            self._license_step_data = (
                client,
                category,
                email,
                password,
            )

            thread = QThread(window)
            worker = ActionWorker(
                Licencias.crear_licencia1,
                client,
                category,
                email,
                password,
            )
            worker.moveToThread(thread)
            thread.started.connect(worker.action)
            worker.finished.connect(self._on_license_step_completed)
            worker.finished.connect(thread.quit)
            worker.finished.connect(worker.deleteLater)
            thread.finished.connect(thread.deleteLater)

            self._license_step_thread = thread
            self._license_step_worker = worker
            thread.start()
            
        after.clicked.connect(lambda: conexion(owner, category, mail, password))

        panel_layout.addLayout(action, 5, 0, 5, 2)

    def crearLicPt2 (self, window, client, category, email, password, on_success=None):
        # Configuración de la pantalla
        self.setWindowTitle("Crear licencia")

        #Formatos
        formato = "yyyy-MM-dd"

        #Frame que muestra los datos
        panel = QFrame(self)
        panel.setObjectName("createPanel")
        self.add_panel(panel)

        #Layout del panel
        panel_layout = QGridLayout(panel)
        panel_layout.setContentsMargins(20, 18, 20, 28)
        panel_layout.setSpacing(5)

        #Botón de retorno
        back_btn = QPushButton()
        back_btn.setObjectName("back_btn")
        back_btn.setFixedSize(QSize(80, 80))
        back_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "back_arrow.svg"
        back_btn.setIcon(QIcon(str(back_path)))
        back_btn.setIconSize(QSize(75, 75))
        
        #Función del botón de retorno
        def goBack():
            self.show_subscreen(
                lambda screen: screen.crearLicPt1(
                    window,
                    on_success=on_success,
                ),
                (910, 683),
                (1365, 1025),
            )
            self.close()

        back_btn.clicked.connect(lambda: goBack())

        #Título
        create_lic_t1 = QLabel("Crear una licencia")
        create_lic_t1.setObjectName("t1")
        create_lic_t1.setAlignment(Qt.AlignmentFlag.AlignCenter)

        #Layout del título
        title_layout = QHBoxLayout()
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(0)
        title_layout.addWidget(back_btn, alignment=Qt.AlignmentFlag.AlignLeft)
        title_layout.addStretch(1)
        title_layout.addWidget(create_lic_t1)
        title_layout.addStretch(1)
        title_layout.addSpacing(back_btn.width())
        panel_layout.addLayout(title_layout, 0, 0, 1, 3)

        #Texto de instrucciones
        _, login_url = Categorias.hipervinculo_categoria(category)
        _, client_name = Clientes.nombre_cliente(client)
        _, category_name = Categorias.nombre_categoria(category)
        if login_url:
            login_text = f'<a href="{escape_html(login_url, quote=True)}">INICIAR SESIÓN</a>'
        else:
            print("No se encontró el hipervínculo de la categoría.")
            login_text = "INICIAR SESIÓN"
        instruction = QLabel(
            f"Para crear la licencia de {escape_html(client_name)},<br>"
            f"es requerido {login_text} en la página de la<br>"
            f"licencia {escape_html(category_name)} para poder introducir la licencia"
        )
        instruction.setObjectName("l1")
        instruction.setTextFormat(Qt.TextFormat.RichText)
        instruction.setAlignment(Qt.AlignmentFlag.AlignCenter)
        instruction.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        instruction.setOpenExternalLinks(True)
        panel_layout.addWidget(instruction, 1, 0, 1, 3, alignment=Qt.AlignmentFlag.AlignCenter)

        #Texto del correo
        mail_txt = QLabel(email)
        mail_txt.setObjectName("t2")
        panel_layout.addWidget(mail_txt, 2, 0, alignment=Qt.AlignmentFlag.AlignCenter)

        #Contraseña del correo
        pass_txt = QLabel(password)
        pass_txt.setObjectName("t2")
        panel_layout.addWidget(pass_txt, 2, 2, alignment = Qt.AlignmentFlag.AlignCenter)

        #Clave de la licencia
        #Texto
        key_text = QLabel("Clave de la licencia")
        key_text.setObjectName("l2")
        panel_layout.addWidget(key_text, 3, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        key = QLineEdit()
        key.setObjectName("addedit")
        key.setPlaceholderText("XXXXX-XXXXX-XXXXX-XXXXX")
        key.setFixedHeight(50)
        key.setFixedWidth(475)
        panel_layout.addWidget(key, 3, 2, alignment=Qt.AlignmentFlag.AlignRight)

        #Fecha de inicio de la licencia
        #Texto
        start_text = QLabel("Fecha de inicio de la licencia")
        start_text.setObjectName("l2")
        panel_layout.addWidget(start_text, 4, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        startdate = QLineEdit()
        startdate.setObjectName("addedit")
        startdate.setPlaceholderText("YYYY-MM-DD")
        startdate.setFixedHeight(50)
        startdate.setFixedWidth(475)
        startdate.setTextMargins(0, 0, 50, 0)

        #Botón del calendario
        startcal_btn = QPushButton(panel)
        startcal_btn.setObjectName("cal_btn")
        startcal_btn.setFixedSize(QSize(45, 45))
        cal_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "calendar.svg"
        startcal_btn.setIcon(QIcon(str(cal_path)))
        startcal_btn.setIconSize(QSize(40, 40))

        #Layout de la fecha (LineEdit)
        startdate_layout = QGridLayout()
        startdate_layout.setContentsMargins(0, 0, 0, 0)
        startdate_layout.setSpacing(0)
        startdate_layout.addWidget(startdate, 0, 0)
        startdate_layout.addWidget(
            startcal_btn,
            0,
            0,
            alignment=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
        )
        panel_layout.addLayout(startdate_layout, 4, 2, alignment=Qt.AlignmentFlag.AlignRight)
        startcal_btn.raise_()

        #Fecha de finalizado de la licencia
        #Texto
        end_text = QLabel("Fecha de caducidad de la licencia")
        end_text.setObjectName("l2")
        panel_layout.addWidget(end_text, 5, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        enddate = QLineEdit()
        enddate.setObjectName("addedit")
        enddate.setPlaceholderText("YYYY-MM-DD")
        enddate.setFixedHeight(50)
        enddate.setFixedWidth(475)
        enddate.setTextMargins(0, 0, 50, 0)

        #Botón del calendario
        endcal_btn = QPushButton(panel)
        endcal_btn.setObjectName("cal_btn")
        endcal_btn.setFixedSize(QSize(45, 45))
        cal_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "calendar.svg"
        endcal_btn.setIcon(QIcon(str(cal_path)))
        endcal_btn.setIconSize(QSize(40, 40))

        #Layout de la fecha (LineEdit)
        enddate_layout = QGridLayout()
        enddate_layout.setContentsMargins(0, 0, 0, 0)
        enddate_layout.setSpacing(0)
        enddate_layout.addWidget(enddate, 0, 0)
        enddate_layout.addWidget(
            endcal_btn,
            0,
            0,
            alignment=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
        )
        panel_layout.addLayout(enddate_layout, 5, 2, alignment=Qt.AlignmentFlag.AlignRight)
        endcal_btn.raise_()

        #Función del botón de calendario de inicio
        def actualizar_fechas(fecha_inicio):
            confirm, months = Categorias.fecha_categoria(category)
            if not confirm or not months:
                print(months)
                return            
            else:
                startdate.setText(fecha_inicio.toString(formato))
                fecha_caducidad = fecha_inicio.addMonths(months[0])
                enddate.setText(fecha_caducidad.toString(formato))

        def toggle_startdate():
            self.show_subscreen(
            lambda screen: screen.calendario(actualizar_fechas),
            (400, 300),
            (600, 450),
        )

        #Función del botón de calendario final
        def toggle_enddate():
            self.show_subscreen(
                lambda screen: screen.calendario(
                    lambda fecha: enddate.setText(fecha.toString(formato))
                ),
                (400, 300),
                (600, 450),
            )

        #Asignación de botones
        startcal_btn.clicked.connect(toggle_startdate)
        endcal_btn.clicked.connect(toggle_enddate)

        #Layout para los botones
        action = QHBoxLayout()
        action.setContentsMargins(0, 0, 0, 0)
        action.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        action.setSpacing(20)

        #Botón de cancelar
        cancel = QPushButton("Cancelar")
        cancel.setObjectName("cancel_btn")
        cancel.setFixedSize(QSize(400, 80))
        action.addWidget(cancel, alignment=Qt.AlignmentFlag.AlignCenter)

        #Función del botón de cancelar
        cancel.clicked.connect(lambda: self.close())

        #Botón de seguir
        after = QPushButton("Crear")
        after.setObjectName("create_btn")
        after.setFixedSize(QSize(400, 80))
        action.addWidget(after, alignment=Qt.AlignmentFlag.AlignCenter)

        #Función del botón de seguir
        def conexion(code, register, finish):
            #Los datos de uso
            key = code.text().strip()
            start = register.text().strip()
            end = finish.text().strip()

            #Componentes de la pantalla de carga
            loading_screen = LoadingScreen(self)
            self._client_loading = loading_screen
            loading_screen.setGeometry(self.rect())
            loading_screen.loading_screen(window)
            loading_screen.show()
            loading_screen.raise_()
            self._add_license_on_success = on_success

            #El componente y el hilo para accionar
            thread = QThread(window)
            worker = ActionWorker(Licencias.crear_licencia2, client, category, email, password, key, start, end)
            worker.moveToThread(thread)
            thread.started.connect(worker.action)
            self._license_action = "crear"
            worker.finished.connect(self._on_license_action)
            worker.finished.connect(thread.quit)
            worker.finished.connect(worker.deleteLater)
            thread.finished.connect(thread.deleteLater)

            #Creación del componente
            self._add_license_thread = thread
            self._add_license_worker = worker
            thread.start()

        after.clicked.connect(lambda: conexion(key, startdate, enddate))

        panel_layout.addLayout(action, 6, 0, 6, 3)

    def actualizarLic(self, window, identity, on_success=None):
        #Función de la lista
        confirm, list = Licencias.licencia_especifica(identity)

        if not confirm:
            Alert(
                parent = self.windowFilePath,
                type = "Error",
                title = "Error al llamar la categoría",
                message = str(list),
                alert_type = AlertType.ERROR,
                actions = (AlertAction.OK,),
            ).exec()
            return

        # Configuración de la pantalla
        self.setWindowTitle("Actualizar licencia")

        #Formatos
        formato = "yyyy-MM-dd"

        #Frame que muestra los datos
        panel = QFrame(self)
        panel.setObjectName("updatePanel")
        self.add_panel(panel)

        #Layout del panel
        panel_layout = QGridLayout(panel)
        panel_layout.setContentsMargins(20, 18, 20, 28)
        panel_layout.setSpacing(5)

        #Título
        update_lic_t1 = QLabel("Actualizar una licencia")
        update_lic_t1.setObjectName("t1")
        update_lic_t1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        panel_layout.addWidget(update_lic_t1, 0, 0, 1, 2, alignment=Qt.AlignmentFlag.AlignCenter)

        #Texto de instrucciones
        _, login_url = Categorias.hipervinculo_categoria(list[1])
        _, client_name = Clientes.nombre_cliente(list[0])
        _, category_name = Categorias.nombre_categoria(list[1])
        if login_url:
            login_text = f'<a href="{escape_html(login_url, quote=True)}">INICIAR SESIÓN</a>'
        else:
            print("No se encontró el hipervínculo de la categoría.")
            login_text = "INICIAR SESIÓN"
        instruction = QLabel(
            f"Para actualizar la licencia de {escape_html(client_name)},<br>"
            f"es requerido {login_text} en la página de la<br>"
            f"licencia {escape_html(category_name)} para poder introducir la licencia"
        )
        instruction.setObjectName("l1")
        instruction.setTextFormat(Qt.TextFormat.RichText)
        instruction.setAlignment(Qt.AlignmentFlag.AlignCenter)
        instruction.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        instruction.setOpenExternalLinks(True)
        panel_layout.addWidget(instruction, 1, 0, 1, 2, alignment=Qt.AlignmentFlag.AlignCenter)

        #Texto del correo
        mail_txt = QLabel(str(list[2]))
        mail_txt.setObjectName("t2")
        panel_layout.addWidget(mail_txt, 2, 0, alignment = Qt.AlignmentFlag.AlignCenter)

        #Contraseña del correo
        pass_txt = QLabel(str(list[3]))
        pass_txt.setObjectName("t2")
        panel_layout.addWidget(pass_txt, 2, 1, alignment = Qt.AlignmentFlag.AlignCenter)

        #Clave de la licencia
        #Texto
        key_text = QLabel("Clave de la licencia")
        key_text.setObjectName("l2")
        panel_layout.addWidget(key_text, 3, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        key = QLineEdit()
        key.setText(str(list[4]))
        key.setPlaceholderText("XXXXX-XXXXX-XXXXX-XXXXX")
        key.setObjectName("addedit")
        key.setFixedHeight(50)
        key.setFixedWidth(475)
        panel_layout.addWidget(key, 3, 1, alignment=Qt.AlignmentFlag.AlignRight)

        #Fecha de inicio de la licencia
        #Texto
        start_text = QLabel("Fecha de inicio de la cuenta")
        start_text.setObjectName("l2")
        panel_layout.addWidget(start_text, 4, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        startdate = QLineEdit()
        startdate.setText(list[5])
        startdate.setPlaceholderText("YYYY-MM-DD")
        startdate.setObjectName("addedit")
        startdate.setFixedHeight(50)
        startdate.setFixedWidth(475)
        startdate.setTextMargins(0, 0, 50, 0)

        #Botón del calendario
        startcal_btn = QPushButton(panel)
        startcal_btn.setObjectName("cal_btn")
        startcal_btn.setFixedSize(QSize(45, 45))
        cal_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "calendar.svg"
        startcal_btn.setIcon(QIcon(str(cal_path)))
        startcal_btn.setIconSize(QSize(40, 40))

        #Layout de la fecha (LineEdit)
        startdate_layout = QGridLayout()
        startdate_layout.setContentsMargins(0, 0, 0, 0)
        startdate_layout.setSpacing(0)
        startdate_layout.addWidget(startdate, 0, 0)
        startdate_layout.addWidget(
            startcal_btn,
            0,
            0,
            alignment=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
        )
        panel_layout.addLayout(startdate_layout, 4, 1, alignment=Qt.AlignmentFlag.AlignRight)
        startcal_btn.raise_()

        #Fecha de finalizado de la licencia
        #Texto
        end_text = QLabel("Fecha de caducidad de la cuenta")
        end_text.setObjectName("l2")
        panel_layout.addWidget(end_text, 5, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        enddate = QLineEdit()
        enddate.setText(list[6])
        enddate.setPlaceholderText("YYYY-MM-DD")
        enddate.setObjectName("addedit")
        enddate.setFixedHeight(50)
        enddate.setFixedWidth(475)
        enddate.setTextMargins(0, 0, 50, 0)

        #Botón del calendario
        endcal_btn = QPushButton(panel)
        endcal_btn.setObjectName("cal_btn")
        endcal_btn.setFixedSize(QSize(45, 45))
        cal_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "calendar.svg"
        endcal_btn.setIcon(QIcon(str(cal_path)))
        endcal_btn.setIconSize(QSize(40, 40))

        #Layout de la fecha (LineEdit)
        enddate_layout = QGridLayout()
        enddate_layout.setContentsMargins(0, 0, 0, 0)
        enddate_layout.setSpacing(0)
        enddate_layout.addWidget(enddate, 0, 0)
        enddate_layout.addWidget(
            endcal_btn,
            0,
            0,
            alignment=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
        )
        panel_layout.addLayout(enddate_layout, 5, 1, alignment=Qt.AlignmentFlag.AlignRight)
        endcal_btn.raise_()

        #Función del botón de calendario de inicio
        def actualizar_fechas(fecha_inicio):
            confirm, months = Categorias.fecha_categoria(list[1])
            if not confirm or not months:
                print(months)
                return            
            else:
                startdate.setText(fecha_inicio.toString(formato))
                fecha_caducidad = fecha_inicio.addMonths(months[0])
                enddate.setText(fecha_caducidad.toString(formato))

        def toggle_startdate():
            self.show_subscreen(
            lambda screen: screen.calendario(actualizar_fechas),
            (400, 300),
            (600, 450),
        )

        #Función del botón de calendario final
        def toggle_enddate():
            self.show_subscreen(
                lambda screen: screen.calendario(
                    lambda fecha: enddate.setText(fecha.toString(formato))
                ),
                (400, 300),
                (600, 450),
            )

        #Asignación de botones
        startcal_btn.clicked.connect(toggle_startdate)
        endcal_btn.clicked.connect(toggle_enddate)

        #Layout para los botones
        action = QHBoxLayout()
        action.setContentsMargins(0, 0, 0, 0)
        action.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        action.setSpacing(20)        

        #Botón de cancelar
        cancel = QPushButton("Cancelar")
        cancel.setObjectName("cancel_btn")
        cancel.setFixedSize(QSize(400, 80))
        action.addWidget(cancel, alignment=Qt.AlignmentFlag.AlignCenter)

        #Función del botón de cancelar
        cancel.clicked.connect(lambda: self.close())

        #Botón de actualizar
        after = QPushButton("Actualizar")
        after.setObjectName("actualizar_btn")
        after.setFixedSize(QSize(400, 80))
        action.addWidget(after, alignment=Qt.AlignmentFlag.AlignCenter)

        panel_layout.addLayout(action, 6, 0, 6, 2, alignment=(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom))

        #Función del botón de actualizar
        def actualizar(licence, key, startdate, enddate):
            llave = key.text().strip()
            inicio = startdate.text().strip()
            final = enddate.text().strip()

            #Componentes de la pantalla de carga
            loading_screen = LoadingScreen(self)
            self._client_loading = loading_screen
            loading_screen.setGeometry(self.rect())
            loading_screen.loading_screen(window)
            loading_screen.show()
            loading_screen.raise_()
            self._add_license_on_success = on_success

            #El componente y el hilo para accionar
            thread = QThread(window)
            worker = ActionWorker(Licencias.actualizar_licencia, licence, llave, inicio, final)
            worker.moveToThread(thread)
            thread.started.connect(worker.action)
            self._license_action = "actualizar"
            worker.finished.connect(self._on_license_action)
            worker.finished.connect(thread.quit)
            worker.finished.connect(worker.deleteLater)
            thread.finished.connect(thread.deleteLater)

            #Creación del componente
            self._add_license_thread = thread
            self._add_license_worker = worker
            thread.start()
            
        after.clicked.connect(lambda: actualizar(identity, key, startdate, enddate))

    def modificarLic(self, window, identity, on_success=None):
        #Función de la licencia a modificar
        confirm, list = Licencias.licencia_especifica(identity)

        if not confirm:
            Alert(
                parent = self.windowFilePath,
                type = "Error",
                title = "Error al llamar la licencia",
                message = str(list),
                alert_type = AlertType.ERROR,
                actions = (AlertAction.OK,),
            ).exec()
            return

        # Configuración de la pantalla
        self.setWindowTitle("Modificar licencia")

        #Formatos
        formato = "yyyy-MM-dd"

        #Frame que muestra los datos
        panel = QFrame(self)
        panel.setObjectName("modifyPanel")
        self.add_panel(panel)

        #Layout del panel
        panel_layout = QGridLayout(panel)
        panel_layout.setContentsMargins(20, 18, 20, 28)
        panel_layout.setSpacing(5)

        #Título
        modify_lic_t1 = QLabel("Modificar una licencia")
        modify_lic_t1.setObjectName("t1")
        panel_layout.addWidget(modify_lic_t1, 0, 0, 1, 2, alignment=Qt.AlignmentFlag.AlignCenter)

        #Dueño de la licencia
        #Texto
        owner_text = QLabel("Dueño")
        owner_text.setObjectName("l2")
        panel_layout.addWidget(owner_text, 1, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #Contenedor de texto
        owner = SelectComboBox()
        owner.setPlaceholderText("Selecciona un dueño")
        owner.setObjectName("select")
        owner.setFixedWidth(475)
        owner.setFixedHeight(50)
        panel_layout.addWidget(owner, 1, 1, alignment=Qt.AlignmentFlag.AlignRight)

        self.cargar_clientes(owner)
        owner.setCurrentIndex(owner.findData(list[0]))

        #Categoría de la licencia
        #Texto
        cate_text = QLabel("Categoría")
        cate_text.setObjectName("l2")
        panel_layout.addWidget(cate_text, 2, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #Contenedor de texto
        category = SelectComboBox()
        category.setPlaceholderText("Selecciona una categoría")
        category.setObjectName("select")
        category.setFixedWidth(475)
        category.setFixedHeight(50)
        panel_layout.addWidget(category, 2, 1, alignment=Qt.AlignmentFlag.AlignRight)

        #Función para el contenedor del texto
        self.cargar_categoria(category)
        category.setCurrentIndex(category.findData(list[1]))

        #Correo de la licencia
        #Texto
        mail_text = QLabel("Correo de la cuenta")
        mail_text.setObjectName("l2")
        panel_layout.addWidget(mail_text, 3, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        mail = QLineEdit()
        mail.setText(list[2])
        mail.setPlaceholderText("correo@example.com")
        mail.setObjectName("addedit")
        mail.setFixedHeight(50)
        mail.setFixedWidth(475)
        panel_layout.addWidget(mail, 3, 1, alignment=Qt.AlignmentFlag.AlignRight)

        #Contraseña de la licencia
        #Texto
        pass_text = QLabel("Contraseña de la cuenta")
        pass_text.setObjectName("l2")
        panel_layout.addWidget(pass_text, 4, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        password = QLineEdit()
        password.setText(str(list[3]))
        password.setPlaceholderText("••••••••")
        password.setObjectName("addedit")
        password.setFixedHeight(50)
        password.setFixedWidth(475)
        password.setTextMargins(0, 0, 50, 0)
        password.setEchoMode(QLineEdit.EchoMode.Password)

        #Botón de privacidad
        show_btn = QPushButton(panel)
        show_btn.setObjectName("show_btn")
        show_btn.setFixedSize(QSize(45, 45))
        show_return_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "eye.svg"
        hide_return_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "eye_neg.svg"
        show_icon = QIcon(str(show_return_path))
        hide_icon = QIcon(str(hide_return_path))
        show_btn.setIcon(show_icon)
        show_btn.setIconSize(QSize(38, 38))

        #Layout de la contraseña (LineEdit)
        password_layout = QGridLayout()
        password_layout.setContentsMargins(0, 0, 0, 0)
        password_layout.setSpacing(0)
        password_layout.addWidget(password, 0, 0)
        password_layout.addWidget(
            show_btn,
            0,
            0,
            alignment=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
        )
        panel_layout.addLayout(password_layout, 4, 1, alignment=Qt.AlignmentFlag.AlignRight)
        show_btn.raise_()

        #Función del botón de privacidad
        def toggle_privacy():
            is_password_hidden = password.echoMode() == QLineEdit.EchoMode.Password
            password.setEchoMode(
                QLineEdit.EchoMode.Normal if is_password_hidden else QLineEdit.EchoMode.Password
            )
            show_btn.setIcon(show_icon if is_password_hidden else hide_icon)

        show_btn.clicked.connect(toggle_privacy)

        #Clave de la licencia
        #Texto
        key_text = QLabel("Clave de la licencia")
        key_text.setObjectName("l2")
        panel_layout.addWidget(key_text, 5, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        key = QLineEdit()
        key.setText(str(list[4]))
        key.setPlaceholderText("XXXXX-XXXXX-XXXXX-XXXXX")
        key.setObjectName("addedit")
        key.setFixedHeight(50)
        key.setFixedWidth(475)
        panel_layout.addWidget(key, 5, 1, alignment=Qt.AlignmentFlag.AlignRight)

        #Fecha de inicio de la licencia
        #Texto
        start_text = QLabel("Fecha de inicio de la licencia")
        start_text.setObjectName("l2")
        panel_layout.addWidget(start_text, 6, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        startdate = QLineEdit()
        startdate.setText(str(list[5]))
        startdate.setPlaceholderText("YYYY-MM-DD")
        startdate.setObjectName("addedit")
        startdate.setFixedHeight(50)
        startdate.setFixedWidth(475)
        startdate.setTextMargins(0, 0, 50, 0)

        #Botón de calendario
        startcal_btn = QPushButton(panel)
        startcal_btn.setObjectName("cal_btn")
        startcal_btn.setFixedSize(QSize(45, 45))
        cal_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "calendar.svg"
        startcal_btn.setIcon(QIcon(str(cal_path)))
        startcal_btn.setIconSize(QSize(40, 40))

        #Layout de la fecha (LineEdit)
        startdate_layout = QGridLayout()
        startdate_layout.setContentsMargins(0, 0, 0, 0)
        startdate_layout.setSpacing(0)
        startdate_layout.addWidget(startdate, 0, 0)
        startdate_layout.addWidget(
            startcal_btn,
            0,
            0,
            alignment=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
        )
        panel_layout.addLayout(startdate_layout, 6, 1, alignment=Qt.AlignmentFlag.AlignRight)
        startcal_btn.raise_()

        #Fecha de finalizado de la licencia
        #Texto
        end_text = QLabel("Fecha de caducidad de la licencia")
        end_text.setObjectName("l2")
        panel_layout.addWidget(end_text, 7, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        enddate = QLineEdit()
        enddate.setText(str(list[6]))
        enddate.setPlaceholderText("YYYY-MM-DD")
        enddate.setObjectName("addedit")
        enddate.setFixedHeight(50)
        enddate.setFixedWidth(475)
        enddate.setTextMargins(0, 0, 50, 0)

        #Botón de calendario
        endcal_btn = QPushButton(panel)
        endcal_btn.setObjectName("cal_btn")
        endcal_btn.setFixedSize(QSize(45, 45))
        cal_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "calendar.svg"
        endcal_btn.setIcon(QIcon(str(cal_path)))
        endcal_btn.setIconSize(QSize(40, 40))

        #Layout de la fecha (LineEdit)
        enddate_layout = QGridLayout()
        enddate_layout.setContentsMargins(0, 0, 0, 0)
        enddate_layout.setSpacing(0)
        enddate_layout.addWidget(enddate, 0, 0)
        enddate_layout.addWidget(
            endcal_btn,
            0,
            0,
            alignment=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
        )
        panel_layout.addLayout(enddate_layout, 7, 1, alignment=Qt.AlignmentFlag.AlignRight)
        endcal_btn.raise_()

        #Función del botón de calendario de inicio
        def actualizar_fechas(fecha_inicio):
            confirm, months = Categorias.fecha_categoria(list[1])
            if not confirm or not months:
                print(months)
                return            
            else:
                startdate.setText(fecha_inicio.toString(formato))
                fecha_caducidad = fecha_inicio.addMonths(months[0])
                enddate.setText(fecha_caducidad.toString(formato))

        def toggle_startdate():
            self.show_subscreen(
            lambda screen: screen.calendario(actualizar_fechas),
            (400, 300),
            (600, 450),
        )

        #Función del botón de calendario final
        def toggle_enddate():
            self.show_subscreen(
                lambda screen: screen.calendario(
                    lambda fecha: enddate.setText(fecha.toString(formato))
                ),
                (400, 300),
                (600, 450),
            )

        #Asignación de botones
        startcal_btn.clicked.connect(toggle_startdate)
        endcal_btn.clicked.connect(toggle_enddate)

        #Layout para los botones
        action = QHBoxLayout()
        action.setContentsMargins(0, 0, 0, 0)
        action.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        action.setSpacing(20)

        #Botón de cancelar
        cancel = QPushButton("Cancelar")
        cancel.setObjectName("cancel_btn")
        cancel.setFixedSize(QSize(400, 80))
        action.addWidget(cancel, alignment=Qt.AlignmentFlag.AlignCenter)

        #Función del botón de cancelar
        cancel.clicked.connect(lambda: self.close())

        #Botón de seguir
        after = QPushButton("Modificar")
        after.setObjectName("modificar_btn")
        after.setFixedSize(QSize(400, 80))
        action.addWidget(after, alignment=Qt.AlignmentFlag.AlignCenter)

        panel_layout.addLayout(action, 8, 0, 8, 2, alignment=(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom))

        #Función del botón de seguir
        def modificar(ide, client, category, email, password, key, start, end):
            cli = client.currentData()
            cat = category.currentData()
            mail = email.text().strip()
            pas = password.text().strip()
            code = key.text().strip()
            date = start.text().strip()
            cad = end.text().strip()            

            #Componentes de la pantalla de carga
            loading_screen = LoadingScreen(self)
            self._client_loading = loading_screen
            loading_screen.setGeometry(self.rect())
            loading_screen.loading_screen(window)
            loading_screen.show()
            loading_screen.raise_()
            self._add_license_on_success = on_success

            #El componente y el hilo para accionar
            thread = QThread(window)
            worker = ActionWorker(Licencias.modificar_licencia, ide, cli, cat, mail, pas, code, date, cad)
            worker.moveToThread(thread)
            thread.started.connect(worker.action)
            self._license_action = "modificar"
            worker.finished.connect(self._on_license_action)
            worker.finished.connect(thread.quit)
            worker.finished.connect(worker.deleteLater)
            thread.finished.connect(thread.deleteLater)

            #Creación del componente
            self._add_license_thread = thread
            self._add_license_worker = worker
            thread.start()
            
        after.clicked.connect(lambda: modificar(identity, owner, category, mail, password, key, startdate, enddate))

    def verCliente(self, cli_uuid):
        # Configuración de la pantalla
        self.setWindowTitle("Observar a un cliente")

        #Frame que muestra los datos
        panel = QFrame(self)
        panel.setObjectName("watchPanel")
        self.add_panel(panel)

        #Layout del panel
        panel_layout = QGridLayout(panel)
        panel_layout.setContentsMargins(20, 18, 20, 28)
        panel_layout.setSpacing(5)

        #Botón de retorno
        back_btn = QPushButton()
        back_btn.setObjectName("back_btn")
        back_btn.setFixedSize(QSize(80, 80))
        back_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "back_arrow.svg"
        back_btn.setIcon(QIcon(str(back_path)))
        back_btn.setIconSize(QSize(75, 75))
        panel_layout.addWidget(back_btn, 0, 0, alignment=Qt.AlignmentFlag.AlignLeft)
        
        #Función del botón de retorno
        back_btn.clicked.connect(lambda: self.close())

        #Título
        see_cli_t1 = QLabel("Cargando...")
        see_cli_t1.setObjectName("t1")
        self._client_name = see_cli_t1
        panel_layout.addWidget(see_cli_t1, 0, 1, 1, 2, alignment=Qt.AlignmentFlag.AlignCenter)

        #Correo de contacto
        #Título
        mail_title = QLabel("Correo de contacto")
        mail_title.setObjectName("t2")
        panel_layout.addWidget(mail_title, 1, 0, 1, 1, alignment=Qt.AlignmentFlag.AlignLeft)

        #Texto
        mail_text = QLabel("Cargando...")
        mail_text.setObjectName("l2")
        self._client_mail = mail_text
        panel_layout.addWidget(mail_text, 1, 2, alignment=Qt.AlignmentFlag.AlignRight)

        #Contraseña de contacto
        #Título
        phone_title = QLabel("Número de contacto")
        phone_title.setObjectName("t2")
        panel_layout.addWidget(phone_title, 2, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #Texto
        phone_text = QLabel("Cargando...")
        phone_text.setObjectName("l2")
        self._client_phone = phone_text
        panel_layout.addWidget(phone_text, 2, 2, alignment=Qt.AlignmentFlag.AlignRight)

        #Titulo de la lista de licencias
        list_title = QLabel("Licencias del cliente")
        list_title.setObjectName("t2")
        panel_layout.addWidget(list_title, 3, 0, 1, 3, alignment=Qt.AlignmentFlag.AlignLeft)

        #Frame desplazable que contiene las licencias
        see_scroll = QScrollArea()
        see_scroll.setObjectName("scroller")
        see_scroll.setWidgetResizable(True)
        see_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        see_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        see_scroll.setFrameShape(QFrame.Shape.NoFrame)
        see_scroll.setFixedHeight(200)

        #Frame contenedor del contenido
        see_content = QWidget()
        see_content.setObjectName("secondary_frame")

        #Layout para licencias en general
        see_frame = QVBoxLayout()
        see_frame.setContentsMargins(15, 10, 15, 10)
        see_frame.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        #Layout del scroll (para separarlo de las paredes)
        see_scroll_layout = QHBoxLayout()
        see_scroll_layout.setContentsMargins(35, 0, 35, 20)

        #Contenido del scroll
        see_content.setLayout(see_frame)
        see_scroll.setWidget(see_content)
        see_scroll_layout.addWidget(see_scroll)
        panel_layout.addLayout(see_scroll_layout, 4, 0, 1, 3)

        #Nombramiento de los frames
        self._client_license_frame = see_frame
        self._client_spinner = LoadingSpinner(see_content)
        see_frame.addWidget(
            self._client_spinner, alignment=Qt.AlignmentFlag.AlignCenter
        )

        #pantalla de carga
        self._client_loading = LoadingScreen(self)
        self._client_loading.setGeometry(self.rect())
        self._client_loading.loading_screen(self.parentWidget())
        self._client_loading.show()
        self._client_loading.raise_()

        #El hilo y el trabajador
        window = self.parentWidget()
        thread = QThread(window)
        worker = ActionWorker(Licencias.licencias_clientes, cli_uuid)
        worker.moveToThread(thread)

        #Trabajador activo
        active_jobs = getattr(window, "_client_details_jobs", None)
        if active_jobs is None:
            active_jobs = {}
            window._client_details_jobs = active_jobs
        active_jobs[thread] = worker

        #Acciones d los hilos y el trabajador
        thread.started.connect(worker.action)
        worker.finished.connect(self._on_client_details_loaded)
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        thread.finished.connect(thread.deleteLater)
        thread.finished.connect(
            lambda thread=thread: active_jobs.pop(thread, None)
        )
        thread.start()

    def crearCliente(self, window, on_success=None):
        # Configuración de la pantalla
        self.setWindowTitle("Crear licencia")

        #Formatos
        formato = "yyyy-MM-dd"

        #Frame que muestra los datos
        panel = QFrame(self)
        panel.setObjectName("createPanel")
        self.add_panel(panel)

        #Layout del panel
        panel_layout = QGridLayout(panel)
        panel_layout.setContentsMargins(20, 18, 20, 28)
        panel_layout.setSpacing(5)

        #Título
        create_cli_t1 = QLabel("Crear un cliente")
        create_cli_t1.setObjectName("t1")
        panel_layout.addWidget(create_cli_t1, 0, 0, 1, 2, alignment=Qt.AlignmentFlag.AlignCenter)

        #Nombre del cliente
        #Texto
        name_text = QLabel("Nombre del cliente")
        name_text.setObjectName("l2")
        panel_layout.addWidget(name_text, 1, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        name = QLineEdit()
        name.setObjectName("addedit")
        name.setPlaceholderText("NombresX ApellidoX ApellidoX")
        name.setFixedHeight(50)
        name.setFixedWidth(475)
        panel_layout.addWidget(name, 1, 1, alignment=Qt.AlignmentFlag.AlignRight)

        #Correo de contacto
        #Texto
        mail_text = QLabel("Correo de contacto")
        mail_text.setObjectName("l2")
        panel_layout.addWidget(mail_text, 2, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        mail = QLineEdit()
        mail.setObjectName("addedit")
        mail.setPlaceholderText("correo@example.com")
        mail.setFixedHeight(50)
        mail.setFixedWidth(475)
        panel_layout.addWidget(mail, 2, 1, alignment=Qt.AlignmentFlag.AlignRight)

        #Número de contacto
        #Texto
        numb_text = QLabel("Número de contacto")
        numb_text.setObjectName("l2")
        panel_layout.addWidget(numb_text, 3, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        numb = QLineEdit()
        numb.setObjectName("addedit")
        numb.setPlaceholderText("123-456-7890")
        numb.setFixedHeight(50)
        numb.setFixedWidth(475)
        panel_layout.addWidget(numb, 3, 1, alignment=Qt.AlignmentFlag.AlignRight)

        #Layout para los botones
        action = QHBoxLayout()
        action.setContentsMargins(0, 0, 0, 0)
        action.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        action.setSpacing(20)

        #Botón de cancelar
        cancel = QPushButton("Cancelar")
        cancel.setObjectName("cancel_btn")
        cancel.setFixedSize(QSize(400, 80))
        action.addWidget(cancel, alignment=Qt.AlignmentFlag.AlignCenter)

        #Función del botón de cancelar
        cancel.clicked.connect(lambda: self.close())

        #Botón de seguir
        after = QPushButton("Crear")
        after.setObjectName("create_btn")
        after.setFixedSize(QSize(400, 80))
        action.addWidget(after, alignment=Qt.AlignmentFlag.AlignCenter)

        panel_layout.addLayout(action, 4, 0, 4, 2, alignment= (Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom))

        #Función del botón de seguir
        def conexion(name, mail, phone):
            nombre = name.text().strip()
            correo = mail.text().strip()
            telefono = phone.text().strip()

            #Componentes de la pantalla de carga
            loading_screen = LoadingScreen(self)
            self._client_loading = loading_screen
            loading_screen.setGeometry(self.rect())
            loading_screen.loading_screen(window)
            loading_screen.show()
            loading_screen.raise_()
            self._add_client_on_success = on_success

            #El componente y el hilo para accionar
            thread = QThread(window)
            worker = ActionWorker(Clientes.crear_cliente, nombre, correo, telefono)
            worker.moveToThread(thread)
            thread.started.connect(worker.action)
            self._client_action = "crear"
            worker.finished.connect(self._on_client_action)
            worker.finished.connect(thread.quit)
            worker.finished.connect(worker.deleteLater)
            thread.finished.connect(thread.deleteLater)

            #Creación del componente
            self._add_client_thread = thread
            self._add_client_worker = worker
            thread.start()

        after.clicked.connect(lambda: conexion(name, mail, numb))

    def modificarCliente(self, window, uuid, on_success=None):
        # Configuración de la pantalla
        self.setWindowTitle("Modificar licencia")

        #Formatos
        formato = "yyyy-MM-dd"

        #Función de los datos del cliente
        _, list = Clientes.cliente_especifico(uuid)

        #Frame que muestra los datos
        panel = QFrame(self)
        panel.setObjectName("modifyPanel")
        self.add_panel(panel)

        #Layout del panel
        panel_layout = QGridLayout(panel)
        panel_layout.setContentsMargins(20, 18, 20, 28)
        panel_layout.setSpacing(5)

        #Título
        modify_cli_t1 = QLabel("Modificar un cliente")
        modify_cli_t1.setObjectName("t1")
        panel_layout.addWidget(modify_cli_t1, 0, 0, 1, 2, alignment=Qt.AlignmentFlag.AlignCenter)

        #Nombre del cliente
        #Texto
        name_text = QLabel("Nombre del cliente")
        name_text.setObjectName("l2")
        panel_layout.addWidget(name_text, 1, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        name = QLineEdit()
        name.setObjectName("addedit")
        name.setPlaceholderText("NombresX ApellidoX ApellidoX")
        name.setText(str(list[1]))
        name.setFixedHeight(50)
        name.setFixedWidth(475)
        panel_layout.addWidget(name, 1, 1, alignment=Qt.AlignmentFlag.AlignRight)

        #Correo de contacto
        #Texto
        mail_text = QLabel("Correo de contacto")
        mail_text.setObjectName("l2")
        panel_layout.addWidget(mail_text, 2, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        mail = QLineEdit()
        mail.setObjectName("addedit")
        mail.setPlaceholderText("correo@example.com")
        mail.setText(str(list[2]))
        mail.setFixedHeight(50)
        mail.setFixedWidth(475)
        panel_layout.addWidget(mail, 2, 1, alignment=Qt.AlignmentFlag.AlignRight)

        #Número de contacto
        #Texto
        numb_text = QLabel("Número de contacto")
        numb_text.setObjectName("l2")
        panel_layout.addWidget(numb_text, 3, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        numb = QLineEdit()
        numb.setObjectName("addedit")
        numb.setPlaceholderText("123-456-7890")
        numb.setText(str(list[3]))
        numb.setFixedHeight(50)
        numb.setFixedWidth(475)
        panel_layout.addWidget(numb, 3, 1, alignment=Qt.AlignmentFlag.AlignRight)

        #Layout para los botones
        action = QHBoxLayout()
        action.setContentsMargins(0, 0, 0, 0)
        action.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        action.setSpacing(20)

        #Botón de cancelar
        cancel = QPushButton("Cancelar")
        cancel.setObjectName("cancel_btn")
        cancel.setFixedSize(QSize(400, 80))
        action.addWidget(cancel, alignment=Qt.AlignmentFlag.AlignCenter)

        #Función del botón de cancelar
        cancel.clicked.connect(lambda: self.close())

        #Botón de seguir
        after = QPushButton("Modificar")
        after.setObjectName("modificar_btn")
        after.setFixedSize(QSize(400, 80))
        action.addWidget(after, alignment=Qt.AlignmentFlag.AlignCenter)

        panel_layout.addLayout(action, 4, 0, 4, 2, alignment=(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom))

        #Función del botón de seguir
        def conexion(ide, name, mail, number):
            nick = name.text().strip()
            email = mail.text().strip()
            numb = number.text().strip()

            #Componentes de la pantalla de carga
            loading_screen = LoadingScreen(self)
            self._client_loading = loading_screen
            loading_screen.setGeometry(self.rect())
            loading_screen.loading_screen(window)
            loading_screen.show()
            loading_screen.raise_()
            self._add_client_on_success = on_success

            #El componente y el hilo para accionar
            thread = QThread(window)
            worker = ActionWorker(Clientes.modificar_cliente, ide, nick, email, numb)
            worker.moveToThread(thread)
            thread.started.connect(worker.action)
            self._client_action = "modificar"
            worker.finished.connect(self._on_client_action)
            worker.finished.connect(thread.quit)
            worker.finished.connect(worker.deleteLater)
            thread.finished.connect(thread.deleteLater)

            #Creación del componente
            self._add_client_thread = thread
            self._add_client_worker = worker
            thread.start()

        after.clicked.connect(lambda: conexion(uuid, name, mail, numb))