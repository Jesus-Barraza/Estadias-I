#Importaciones
from PySide6.QtCore import Qt, QSize, QEvent, QSettings
from PySide6.QtWidgets import (
    QWidget,
    QFrame,
    QScrollArea,
    QHBoxLayout,
    QVBoxLayout,
    QGridLayout,
    QPushButton,
    QLabel,
    QLineEdit,
    QFileDialog,
    QInputDialog,
    QMessageBox,
    QTextEdit,
    QSizePolicy,
)
from PySide6.QtGui import QIcon, QPixmap # type: ignore[import-not-found]
from .component.SwitchCheckBox import SwitchCheckBox
from .model.extras_funct import Categorias, Administracion, Users
from backend.db.copiadb import copiar_base_datos, restaurar_base_datos
from pathlib import Path
import sqlite3

#Funciones del modo oscuro (enserio)
def dark_mode_enabled():
    return QSettings().value("appearance/dark_mode", False, type=bool)

def save_dark_mode(enabled):
    settings = QSettings()
    settings.setValue("appearance/dark_mode", enabled)
    settings.sync()

def apply_theme(window, enabled):
    style_name = "extras_dark.qss" if enabled else "extras.qss"
    style_path = Path(__file__).resolve().parent / "style" / style_name
    window.setStyleSheet(style_path.read_text(encoding="utf-8"))

#Clase de inicio del programa
class Extras():
    def __init__(self, window, function):
        # Datos de la pantalla y abrir menu principal
        super().__init__()
        window.setWindowTitle("Categoría de licencias")
        #window.setMaximumSize(1920, 1080)
        window.setMinimumSize(1280, 720)
        apply_theme(window, dark_mode_enabled())
        match function:
            case "category":
                self.menuCategorias(window)
            case "admin":
                self.menuAdmin(window)
            case "settings":
                self.menuConfig(window)

    def superiorBar(self, window, main, text):
        #Layout de la parte superior del texto
        upper = QVBoxLayout()
        upper.setContentsMargins(0, 0, 0, 0)
        upper.setSpacing(10)

        #Frame de diseño del item
        upper_frame = QFrame()
        upper_frame.setObjectName("upper")

        #cabeza del frame
        upper_head = QHBoxLayout(upper_frame)
        upper_head.setContentsMargins(15, 10, 15, 10)
        upper_head.setAlignment(Qt.AlignmentFlag.AlignTop)
        upper_head.setSpacing(8)

        #Botón de retorno
        #Botón de salida
        exit_button = QPushButton("Regresar")
        exit_button.setObjectName("back_button")
        exit_button.setFixedSize(60, 60)
        #exit_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "exit.svg"
        #exit_button.setIcon(QIcon(str(exit_path)))
        #exit_button.setIconSize(QSize(55, 55))
        upper_head.addWidget(exit_button, alignment=Qt.AlignmentFlag.AlignLeft)

        #Función del botón de salida
        def funcion_exit():
            #Importación
            from .menu import Interfaz

            #Acción
            Interfaz(window)
        
        exit_button.clicked.connect(funcion_exit)

        #Título de la zona
        title = QLabel(text)
        title.setObjectName("ut")
        upper_head.addStretch(1)
        upper_head.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)
        upper_head.addStretch(1)

        upper.addWidget(upper_frame)
        main.addLayout(upper)

    #Función de la lista de usuarios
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

    def lista_usuarios(self, window, frame, search, confirm, list):
        #Función para refrescar la lista
        def refresh_usuarios():
            confirm, list = Users.scroll_users()
            if search is not None:
                search.clear()
            self.clear_layout(frame)
            self.lista_usuarios(window, frame, search, confirm, list)

        if confirm and list:
            for i in range(len(list)):
                #Contenedor de cartas
                col = QVBoxLayout()
                col.setSpacing(15)

                #Creación de los componentes
                #Widgets de las licencias
                card = QWidget()
                card.setObjectName("card")
                card.setFixedSize(330, 500)

                #Frame que contiene el usuario
                us_frame = QVBoxLayout(card)
                us_frame.setContentsMargins(5, 10, 5, 10)
                us_frame.setSpacing(15)

                #id del trabajador
                us_id = QLabel(str(list[i][0]))
                us_id.setObjectName("c")
                us_frame.addWidget(us_id, alignment=Qt.AlignmentFlag.AlignLeft)

                #Nombre del usuario
                us_name = QLabel(str(list[i][1]))
                us_name.setObjectName("p1")
                us_name.setWordWrap(True)
                us_frame.addWidget(us_name, alignment=Qt.AlignmentFlag.AlignHCenter)

                #Correo del usuario
                us_mail = QLabel(str(list[i][2]))
                us_mail.setObjectName("p2")
                us_mail.setWordWrap(True)
                us_frame.addWidget(us_mail, alignment=Qt.AlignmentFlag.AlignHCenter)

                us_frame.addStretch(1)

                #Layouts para las acciones de los botones
                action = QGridLayout()
                action.setSpacing(10)

                #Admin (si hay)
                us_admin = QLabel(" ")
                us_admin.setObjectName("p2")
                if list[i][3] == 1:
                    us_admin.setText("Admin")
                us_frame.addWidget(us_admin, alignment= Qt.AlignmentFlag.AlignHCenter)
                us_frame.addStretch(1)

                #Botón para conceder un admin
                admin_btn = QPushButton("admin")
                admin_btn.setObjectName("admin_btn")
                admin_btn.setFixedSize(QSize(135, 60))
                action.addWidget(admin_btn, 0, 0)

                #Función de conceder admin
                def concede(ide):
                    Administracion.cambiar_admin(ide)
                    refresh_usuarios()

                admin_btn.clicked.connect(
                    lambda _checked=False, us_id = list[i][0]: concede(us_id)
                )

                #Botón para cambiar la contraseña de un usuario
                pass_btn = QPushButton("Contraseña")
                pass_btn.setObjectName("pass_btn")
                pass_btn.setFixedSize(QSize(135, 60))
                action.addWidget(pass_btn, 0, 1)

                #Función de cambiar contraseña
                def cambiar(ide):
                    self.show_subscreen(
                        window, lambda screen: screen.cambiarContrasena(ide, on_success=refresh_usuarios),
                        (910, 683),
                        (1365, 1025)
                    )

                pass_btn.clicked.connect(
                    lambda _checked=False, us_id=list[i][0]: cambiar(us_id)
                )

                #Botón para modificar un usuario
                modify_btn = QPushButton("Modificar")
                modify_btn.setObjectName("modify_btn")
                modify_btn.setFixedSize(QSize(135, 60))
                action.addWidget(modify_btn, 1, 0)

                #Función para modificar usuario
                def modificar(ide):
                    self.show_subscreen(
                        window, lambda screen: screen.modificarUser(ide, on_success=refresh_usuarios),
                        (910, 683),
                        (1365, 1025)
                    )

                modify_btn.clicked.connect(
                    lambda _checked=False, us_id = list[i][0]: modificar(us_id)
                )

                #Botón para eliminar usuarios
                delete_btn = QPushButton("Eliminar")
                delete_btn.setObjectName("delete_btn")
                delete_btn.setFixedSize(QSize(135, 60))
                action.addWidget(delete_btn, 1, 1)

                #Función para borrar usuario
                def retirar(ide):
                    Administracion.eliminar_cuenta(ide)
                    refresh_usuarios()

                delete_btn.clicked.connect(
                    lambda _checked=False, us_id = list[i][0]: retirar(us_id)
                )

                #Agregar todo lo demás
                us_frame.addLayout(action)
                col.addWidget(card, 1)
                frame.addLayout(col)
        else:
            message = (
                "No hay usuarios registrados"
                if confirm
                else str(list)
            )
            not_text = QLabel(message)
            not_text.setObjectName("p3")
            frame.addWidget(not_text, alignment=Qt.AlignmentFlag.AlignCenter)

    def lista_categorias(self, window, frame, search, confirm, list):
        #Función para refrescar la lista
        def refresh_categorias():
            confirm, list = Categorias.lista_categorias()
            if search is not None:
                search.clear()
            self.clear_layout(frame)
            self.lista_categorias(window, frame, search, confirm, list)

        if confirm and list:
            for i in range(len(list)):
                #Contenedor de cartas
                col = QVBoxLayout()
                col.setSpacing(15)

                #Creación de los componentes
                #Widgets de las licencias
                card = QWidget()
                card.setObjectName("card")
                card.setFixedSize(330, 500)

                #Frame que contiene el usuario
                cat_frame = QVBoxLayout(card)
                cat_frame.setContentsMargins(5, 10, 5, 10)
                cat_frame.setSpacing(15)

                #id de las categorías
                cat_id = QLabel(str(list[i][0]))
                cat_id.setObjectName("c")
                cat_frame.addWidget(cat_id, alignment=Qt.AlignmentFlag.AlignLeft)

                #Nombre de la licencia
                cat_name = QLabel(f"{list[i][1]} {list[i][2]}")
                cat_name.setObjectName("p1")
                cat_name.setWordWrap(True)
                cat_frame.addWidget(cat_name, alignment=Qt.AlignmentFlag.AlignHCenter)

                #Frame de los datos extra
                cat_data = QHBoxLayout()
                cat_data.setSpacing(7)

                #Número de usuarios de la licencia
                num_us = QLabel(f"Usuarios: {list[i][3]}")
                num_us.setObjectName("p4")
                num_us.setWordWrap(True)
                cat_data.addWidget(num_us, alignment=Qt.AlignmentFlag.AlignLeft)

                #Duración de la licenica
                cat_per = QLabel(f"Duración: {list[i][6]} meses")
                cat_per.setObjectName("p4")
                cat_per.setWordWrap(True)
                cat_data.addWidget(cat_per, alignment= Qt.AlignmentFlag.AlignRight)

                cat_frame.addLayout(cat_data, 1)
                cat_frame.addStretch(1)

                #Descripción
                desc = QLabel(str(list[i][4]))
                desc.setObjectName("p3")
                desc.setWordWrap(True)
                cat_frame.addWidget(desc, alignment=Qt.AlignmentFlag.AlignCenter)

                #url
                url = QLabel(str(list[i][5]))
                url.setObjectName("p4")
                url.setWordWrap(True)
                url.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
                cat_frame.addWidget(url, alignment=Qt.AlignmentFlag.AlignCenter)
                cat_frame.addStretch(1)

                #Layouts para las acciones de los botones
                action = QHBoxLayout()
                action.setSpacing(12)
                action.setContentsMargins(30, 0, 30, 0)

                #Botón para modificar un usuario
                modify_btn = QPushButton("Modificar")
                modify_btn.setObjectName("modify_btn")
                modify_btn.setFixedSize(QSize(120, 60))
                action.addWidget(modify_btn)

                #Función para modificar usuario
                def modificar(ide):
                    self.show_subscreen(
                        window, lambda screen: screen.modificarCat(ide, on_success=refresh_categorias),
                        (910, 683),
                        (1365, 1025)
                    )

                modify_btn.clicked.connect(
                    lambda _checked=False, cat_id = list[i][0]: modificar(cat_id)
                )

                #Botón para eliminar usuarios
                delete_btn = QPushButton("Eliminar")
                delete_btn.setObjectName("delete_btn")
                delete_btn.setFixedSize(QSize(120, 60))
                action.addWidget(delete_btn)

                #Función para borrar usuario
                def retirar(ide):
                    Categorias.eliminar_categoria(ide)
                    refresh_categorias()

                delete_btn.clicked.connect(
                    lambda _checked=False, cat_id = list[i][0]: retirar(cat_id)
                )

                #Agregar todo lo demás
                cat_frame.addLayout(action)
                col.addWidget(card, 1)
                frame.addLayout(col)
        else:
            message = (
                "No hay categoría de licencias registradas"
                if confirm
                else str(list)
            )
            not_text = QLabel(message)
            not_text.setObjectName("p3")
            frame.addWidget(not_text, alignment=Qt.AlignmentFlag.AlignCenter)

    #Ventana de categorías de licencias
    def menuCategorias(self, window):
        #Widget central
        central_widget = QWidget()
        central_widget.setObjectName("main_widget")
        window.setCentralWidget(central_widget)

        #Layout origen
        main = QVBoxLayout(central_widget)
        main.setContentsMargins(0, 0, 0, 0)
        main.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        #Frame principal
        panel = QFrame(central_widget)
        panel.setObjectName("main_panel")
        panel.setMaximumSize(1280, 870)
        panel.setMinimumSize(850, 580)
        self.panel = panel

        #Barra superior
        self.superiorBar(window, main, "Categorías de las licencias")

        #Layout superior
        up_frame = QHBoxLayout()
        up_frame.setContentsMargins(35, 0, 35, 0)
        up_frame.setAlignment(Qt.AlignmentFlag.AlignBottom)
        up_frame.setSpacing(7)

        #Botón de añadir categoría
        add_btn = QPushButton("Agregar")
        add_btn.setObjectName("add_btn")
        add_btn.setMinimumSize(QSize(120, 60))
        add_btn.setSizePolicy(
            QSizePolicy.Policy.Fixed,
            QSizePolicy.Policy.Fixed,
        )
        up_frame.addWidget(add_btn, alignment=Qt.AlignmentFlag.AlignLeft)

        #Función del botón de agregar clientes
        def refresh_categories():
            search.clear()
            check, categories = Categorias.lista_categorias()
            self.clear_layout(cat_frame)
            self.lista_categorias(
                window, cat_frame, search, check, categories
            )

        def add():
            self.show_subscreen(
                window, lambda screen: screen.crearCat(on_success=refresh_categories),
                (910, 683),
                (1365, 1025),
            )

        add_btn.clicked.connect(add)

        #Barra de búsqueda
        #Layout del buscador
        search_layout = QGridLayout()
        search_layout.setContentsMargins(0, 0, 8, 15)
        search_layout.setSpacing(0)
        search_layout.setAlignment(Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        search = QLineEdit()
        search.setObjectName("search")
        search.setPlaceholderText("Buscar")
        search.setFixedHeight(60)
        search.setMinimumWidth(280)
        search.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )
        search_layout.addWidget(search, 0, 0)

        #Botón de buscar
        search_btn = QPushButton("Buscar")
        search_btn.setObjectName("search_btn")
        search_btn.setFixedSize(QSize(90, 55))
        #search_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "search.svg"
        #search_btn.setIcon(QIcon(str(search_path)))
        #search_btn.setIconSize(QSize(50, 50))
        search_layout.addWidget(search_btn, 0, 0, alignment=Qt.AlignmentFlag.AlignRight)

        #Función del botón de buscar
        def search_client(_checked=False):
            check, group = Categorias.busqueda_categorias(search.text().strip())
            self.clear_layout(cat_frame)
            self.lista_categorias(window, cat_frame, search, check, group)

        search_btn.clicked.connect(search_client)
        search.returnPressed.connect(search_client)

        #Añadir el item de búsqueda
        up_frame.addLayout(search_layout)
        main.addLayout(up_frame)

        #Layout del (único) item
        main_layout = QGridLayout()
        main_layout.setContentsMargins(35, 30, 35, 30)

        #Frame desplazable que contiene las categorias
        cat_scroll = QScrollArea()
        cat_scroll.setObjectName("scroller")
        cat_scroll.setWidgetResizable(True)
        cat_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        cat_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        cat_scroll.setFrameShape(QFrame.Shape.NoFrame)

        #Contenido del frame
        cat_content = QWidget()
        cat_content.setObjectName("secondary_frame")

        #Frame del contenido del scroll
        cat_frame = QHBoxLayout()
        cat_frame.setContentsMargins(15, 8, 15, 8)
        cat_frame.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        cat_frame.setSpacing(18)

        #Layout del scroll (para separarlo de las paredes)
        cat_scroll_layout = QHBoxLayout()
        cat_scroll_layout.setContentsMargins(35, 20, 35, 20)
        
        cat_content.setLayout(cat_frame)
        cat_scroll.setWidget(cat_content)
        cat_scroll_layout.addWidget(cat_scroll)
        main.addLayout(cat_scroll_layout)

        #Invocar la lista de items
        check, group = Categorias.lista_categorias()
        self.lista_categorias(window, cat_frame, None, check, group)
        
    #Ventana de administración
    def menuAdmin(self, window):
        #Widget central
        central_widget = QWidget()
        central_widget.setObjectName("main_widget")
        window.setCentralWidget(central_widget)

        #Layout origen
        main = QVBoxLayout(central_widget)
        main.setContentsMargins(0, 0, 0, 0)
        main.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        #Frame principal
        panel = QFrame(central_widget)
        panel.setObjectName("main_panel")
        panel.setMaximumSize(1280, 870)
        panel.setMinimumSize(850, 580)
        self.panel = panel

        #Barra superior
        self.superiorBar(window, main, "Menú de administración")

        #Layout superior
        up_frame = QHBoxLayout()
        up_frame.setContentsMargins(35, 0, 35, 0)
        up_frame.setAlignment(Qt.AlignmentFlag.AlignBottom)
        up_frame.setSpacing(7)

        #Botón de añadir categoría
        add_btn = QPushButton("Agregar")
        add_btn.setObjectName("add_btn")
        add_btn.setMinimumSize(QSize(120, 60))
        add_btn.setSizePolicy(
            QSizePolicy.Policy.Fixed,
            QSizePolicy.Policy.Fixed,
        )
        up_frame.addWidget(add_btn, alignment=Qt.AlignmentFlag.AlignLeft)

        #Función del botón de agregar clientes
        def refresh_users():
            search.clear()
            check, users = Users.scroll_users()
            self.clear_layout(user_frame)
            self.lista_usuarios(
                window, user_frame, search, check, users
            )

        def add():
            self.show_subscreen(
                window, lambda screen: screen.crearUser(on_success=refresh_users),
                (910, 683),
                (1365, 1025),
            )

        add_btn.clicked.connect(add)

        #Barra de búsqueda
        #Layout del buscador
        search_layout = QGridLayout()
        search_layout.setContentsMargins(0, 0, 8, 15)
        search_layout.setSpacing(0)
        search_layout.setAlignment(Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        search = QLineEdit()
        search.setObjectName("search")
        search.setPlaceholderText("Buscar")
        search.setFixedHeight(60)
        search.setMinimumWidth(280)
        search.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )
        search_layout.addWidget(search, 0, 0)

        #Botón de buscar
        search_btn = QPushButton("Buscar")
        search_btn.setObjectName("search_btn")
        search_btn.setFixedSize(QSize(90, 55))
        #search_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "search.svg"
        #search_btn.setIcon(QIcon(str(search_path)))
        #search_btn.setIconSize(QSize(50, 50))
        search_layout.addWidget(search_btn, 0, 0, alignment=Qt.AlignmentFlag.AlignRight)

        #Función del botón de buscar
        def search_client(_checked=False):
            check, group = Users.search_users(search.text().strip())
            self.clear_layout(user_frame)
            self.lista_usuarios(window, user_frame, search, check, group)

        search_btn.clicked.connect(search_client)
        search.returnPressed.connect(search_client)

        #Añadir el item de búsqueda
        up_frame.addLayout(search_layout)
        main.addLayout(up_frame)

        #Frame desplazable que contiene las cuentas de administración
        user_scroll = QScrollArea()
        user_scroll.setObjectName("scroller")
        user_scroll.setWidgetResizable(True)
        user_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        user_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        user_scroll.setFrameShape(QFrame.Shape.NoFrame)

        #Contenido del frame
        user_content = QWidget()
        user_content.setObjectName("secondary_frame")

        #Frame del contenido del scroll
        user_frame = QHBoxLayout()
        user_frame.setContentsMargins(15, 8, 15, 8)
        user_frame.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        user_frame.setSpacing(18)

        #Layout del scroll (para separarlo de las paredes)
        user_scroll_layout = QVBoxLayout()
        user_scroll_layout.setContentsMargins(35, 20, 35, 20)
        
        user_content.setLayout(user_frame)
        user_scroll.setWidget(user_content)
        user_scroll_layout.addWidget(user_scroll)
        main.addLayout(user_scroll_layout)

        check, group = Users.scroll_users()
        self.lista_usuarios(window, user_frame, None, check, group)

    #Ventana de configuración
    def menuConfig(self, window):
        #Widget central
        central_widget = QWidget()
        central_widget.setObjectName("main_widget")
        window.setCentralWidget(central_widget)

        #Layout origen
        main = QVBoxLayout(central_widget)
        main.setContentsMargins(0, 0, 0, 0)
        main.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        #Frame principal
        panel = QFrame(central_widget)
        panel.setObjectName("main_panel")
        panel.setMaximumSize(1280, 870)
        panel.setMinimumSize(850, 580)
        self.panel = panel

        #Barra superior
        self.superiorBar(window, main, "Configuración")

        #Frame desplazable que contiene las configuraciones
        config_scroll = QScrollArea()
        config_scroll.setObjectName("scroller")
        config_scroll.setWidgetResizable(True)
        config_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        config_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        config_scroll.setFrameShape(QFrame.Shape.NoFrame)

        #Contenido del frame
        config_content = QWidget()
        config_content.setObjectName("secondary_frame")

        #Frame del contenido del scroll
        config_frame = QVBoxLayout()
        config_frame.setContentsMargins(15, 8, 15, 8)
        config_frame.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        config_frame.setSpacing(8)

        #Layout del scroll (para separarlo de las paredes)
        config_scroll_layout = QHBoxLayout()
        config_scroll_layout.setContentsMargins(35, 20, 35, 20)
        
        config_content.setLayout(config_frame)
        config_scroll.setWidget(config_content)
        config_scroll_layout.addWidget(config_scroll)
        main.addLayout(config_scroll_layout)

        #Opción de modo oscuro
        dark_option = QFrame(config_content)
        dark_option.setObjectName("setting_row")
        dark_option.setMinimumHeight(100)
        dark_option.setMaximumHeight(125)
        dark_option.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        dark_layout = QHBoxLayout(dark_option)
        dark_layout.setContentsMargins(22, 14, 18, 14)
        dark_layout.setSpacing(20)

        #Texto de indicación
        dark_label = QLabel("Modo oscuro")
        dark_label.setObjectName("p2")
        dark_layout.addWidget(dark_label, alignment=Qt.AlignmentFlag.AlignLeft)

        #Interruptor visual
        dark = SwitchCheckBox()
        dark.setObjectName("check")
        dark.setAccessibleName("Modo oscuro")
        dark.setToolTip("Activar o desactivar el modo oscuro")
        dark_layout.addWidget(dark, alignment=Qt.AlignmentFlag.AlignRight)
        config_frame.addWidget(dark_option, alignment=Qt.AlignmentFlag.AlignTop)

        #Función del interruptor visual
        dark.setChecked(dark_mode_enabled())

        def on_theme_changed(enabled):
            save_dark_mode(enabled)
            apply_theme(window, enabled)

        dark.toggled.connect(on_theme_changed)

        #Opción de respaldo de base de datos
        copy_option = QFrame(config_content)
        copy_option.setObjectName("setting_row")
        copy_option.setMinimumHeight(100)
        copy_option.setMaximumHeight(125)
        copy_option.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        copy_layout = QHBoxLayout(copy_option)
        copy_layout.setContentsMargins(22, 14, 18, 14)
        copy_layout.setSpacing(20)

        #Texto de indicación
        copy_label = QLabel("Copia portable de la base de datos")
        copy_label.setObjectName("p2")
        copy_layout.addWidget(copy_label, alignment=Qt.AlignmentFlag.AlignLeft)

        #Botón de copia
        copy = QPushButton("Copiar")
        copy.setObjectName("config_btn")
        copy.setAccessibleName("copydb")
        copy.setMinimumSize(QSize(25, 30))
        copy.setToolTip("Crear una copia cifrada que puede restaurarse en otro equipo")
        copy_layout.addWidget(copy, alignment=Qt.AlignmentFlag.AlignRight)
        #Botón para restaurar la base de datos 
        restore = QPushButton("Restaurar")
        restore.setObjectName("config_btn")
        restore.setAccessibleName("restoredb")
        restore.setMinimumSize(QSize(25, 30))
        restore.setToolTip("Restaurar una copia portable")
        copy_layout.addWidget(restore, alignment=Qt.AlignmentFlag.AlignRight)
        config_frame.addWidget(copy_option, alignment=Qt.AlignmentFlag.AlignTop)

        def copy_db():
            destination, _ = QFileDialog.getSaveFileName(
                window,
                "Guardar copia portable",
                str(Path.home() / "licencias.licbackup"),
                "Copias de licencias (*.licbackup)",
            )
            if not destination:
                return
            if not destination.lower().endswith(".licbackup"):
                destination += ".licbackup"

            password, accepted = QInputDialog.getText(
                window,
                "Proteger copia",
                "Contraseña (mínimo 12 caracteres):",
                QLineEdit.EchoMode.Password,
            )
            if not accepted:
                return

            confirmation, accepted = QInputDialog.getText(
                window,
                "Confirmar contraseña",
                "Vuelve a escribir la contraseña:",
                QLineEdit.EchoMode.Password,
            )
            if not accepted:
                return
            if password != confirmation:
                QMessageBox.warning(window, "Copia portable", "Las contraseñas no coinciden.")
                return

            try:
                copiar_base_datos(destination, password)
            except (OSError, RuntimeError, ValueError, sqlite3.Error) as error:
                QMessageBox.critical(window, "Error al crear la copia", str(error))
                return

            QMessageBox.information(
                window,
                "Copia portable",
                f"La copia cifrada se guardó en:\n{destination}",
            )

        def restore_db():
            source, _ = QFileDialog.getOpenFileName(
                window,
                "Seleccionar copia portable",
                str(Path.home()),
                "Copias de licencias (*.licbackup)",
            )
            if not source:
                return

            password, accepted = QInputDialog.getText(
                window,
                "Restaurar copia",
                "Contraseña de la copia:",
                QLineEdit.EchoMode.Password,
            )
            if not accepted:
                return

            try:
                restaurar_base_datos(source, password)
            except (OSError, RuntimeError, ValueError, sqlite3.Error) as error:
                QMessageBox.critical(window, "Error al restaurar la copia", str(error))
                return

            QMessageBox.information(
                window,
                "Restauración preparada",
                "La copia se restaurará al iniciar el programa nuevamente. "
                "Cierra y vuelve a abrir la aplicación.",
            )

        copy.clicked.connect(copy_db)
        restore.clicked.connect(restore_db)

        #Texto indicativo de actualización
        text = QLabel("""No hay más opciones disponibles,
        favor de sugerir mediante el contacto
        o en la siguiente revisión""")
        text.setObjectName("placeholder")
        text.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        config_frame.addWidget(text)

    #Función para abrir la subventana
    def show_subscreen(self, parent_window, build_screen, min_size, max_size):
        screen = Subpantalla(parent_window, min_size, max_size)
        build_screen(screen)
        screen.setGeometry(parent_window.rect())
        screen.show()
        screen.raise_()
        return screen


#Clase de las subpantallas
class Subpantalla(QWidget):
    def __init__(self, parent, min_size, max_size):
        super().__init__(parent)
        self.setObjectName("subscreenOverlay")
        self.setAttribute(Qt.WidgetAttribute.WA_Stylecopyackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        self.min_size = min_size
        self.max_size = max_size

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

    #Crear categoría de licencia
    def crearCat(self, on_success = None):
        # Configuración de la pantalla
        self.setWindowTitle("Crear categoría de licencia")

        #Frame que muestra los datos
        panel = QFrame(self)
        panel.setObjectName("createPanel")
        self.add_panel(panel)

        #Layout del panel
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(20, 18, 20, 28)
        panel_layout.setSpacing(5)

        #Título
        title = QLabel("Crear una categoría")
        title.setObjectName("t1")
        panel_layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Nombre de la categoría
        #Título
        name_label = QLabel("Nombre de la categoría: ")
        name_label.setObjectName("l1")
        panel_layout.addWidget(name_label, alignment=Qt.AlignmentFlag.AlignLeft)

        #Contenedor de texto
        name = QLineEdit()
        name.setObjectName("addedit")
        name.setPlaceholderText("Kaspersky, ESET, Microsoft, etc.")
        name.setFixedHeight(40)
        name.setMinimumWidth(600)
        name.setMaximumWidth(600)
        name.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        panel_layout.addWidget(name, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Tipo de la categoría
        #Título
        type_label = QLabel("Tipo de la categoría: ")
        type_label.setObjectName("l1")
        panel_layout.addWidget(type_label, alignment=Qt.AlignmentFlag.AlignLeft)

        #Contenedor de texto
        type = QLineEdit()
        type.setObjectName("addedit")
        type.setPlaceholderText("Individual, Familiar, etc.")
        type.setFixedHeight(40)
        type.setMinimumWidth(600)
        type.setMaximumWidth(600)
        type.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        panel_layout.addWidget(type, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Número de usuarios
        #Título
        numb_label = QLabel("Número de usuarios de la categoría: ")
        numb_label.setObjectName("l1")
        panel_layout.addWidget(numb_label, alignment=Qt.AlignmentFlag.AlignLeft)

        #Contenedor de texto
        numb = QLineEdit()
        numb.setObjectName("addedit")
        numb.setPlaceholderText("Insertar número de equipos que pueden usar la licencia a la vez")
        numb.setFixedHeight(40)
        numb.setMinimumWidth(600)
        numb.setMaximumWidth(600)
        numb.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        panel_layout.addWidget(numb, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Descripción
        #Título
        cate_label = QLabel("Descripción de la categoría: ")
        cate_label.setObjectName("l1")
        panel_layout.addWidget(cate_label, alignment=Qt.AlignmentFlag.AlignLeft)

        #Contenedor de texto
        cate = QTextEdit()
        cate.setObjectName("addedit")
        cate.setPlaceholderText("Inserta la descripción de la licencia \n\nNótese que estas descripciones aparecerán en la lista en caso de \nnecesitar consultar alguna licencia de venta.")
        cate.setFixedHeight(150)
        cate.setMinimumWidth(600)
        cate.setMaximumWidth(600)
        cate.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        panel_layout.addWidget(cate, alignment=Qt.AlignmentFlag.AlignHCenter)

        #URL de la categoría
        #Título
        url_label = QLabel("URL de la categoría: ")
        url_label.setObjectName("l1")
        panel_layout.addWidget(url_label, alignment=Qt.AlignmentFlag.AlignLeft)

        #Contenedor de texto
        url = QLineEdit()
        url.setObjectName("addedit")
        url.setPlaceholderText("https://...")
        url.setFixedHeight(40)
        url.setMinimumWidth(600)
        url.setMaximumWidth(600)
        url.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        panel_layout.addWidget(url, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Tiempo de vida de la licencia
        #Título
        per_label = QLabel("Tiempo de activación de la licencia: ")
        per_label.setObjectName("l1")
        panel_layout.addWidget(per_label, alignment=Qt.AlignmentFlag.AlignLeft)

        #Contenedor de texto
        per = QLineEdit()
        per.setObjectName("addedit")
        per.setPlaceholderText("Inserta el número de meses de vida de la licencia")
        per.setFixedHeight(40)
        per.setMinimumWidth(600)
        per.setMaximumWidth(600)
        per.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        panel_layout.addWidget(per, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Layout para los botones
        action = QHBoxLayout()
        action.setContentsMargins(0, 0, 0, 0)
        action.setAlignment((Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignBottom))
        action.setSpacing(20)

        #Botón de cancelar
        cancel = QPushButton("Cancelar")
        cancel.setObjectName("cancel_btn")
        cancel.setFixedSize(QSize(200, 60))
        action.addWidget(cancel, alignment=Qt.AlignmentFlag.AlignCenter)

        #Función del botón de cancelar
        cancel.clicked.connect(lambda: self.close())

        #Botón de seguir
        after = QPushButton("Crear")
        after.setObjectName("create_btn")
        after.setFixedSize(QSize(200, 60))
        action.addWidget(after, alignment=Qt.AlignmentFlag.AlignCenter)

        panel_layout.addLayout(action)
        
        #Función del botón de seguir
        def conexion(nombre, tipo, usuarios, descripcion, link, vida):
            name = nombre.text().strip()
            tipe = tipo.text().strip()
            users = usuarios.text().strip()
            desc = descripcion.toPlainText().strip()
            url = link.text().strip()
            temp = vida.text().strip()

            check, message = Categorias.crear_categoria(name, tipe, users, desc, url, temp)

            if check:
                self.close()
                if on_success is not None:
                    on_success()

        after.clicked.connect(lambda: conexion(name, type, numb, cate, url, per))

    #Modificar categoría de licencia
    def modificarCat(self, ide, on_success = None):
        # Configuración de la pantalla
        self.setWindowTitle("Modificar categoría de licencia")

        #Función general de la categoria a modificar
        _, textlist = Categorias.especificar_categoria(ide)

        #Frame que muestra los datos
        panel = QFrame(self)
        panel.setObjectName("modifyPanel")
        self.add_panel(panel)

        #Layout del panel
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(20, 18, 20, 28)
        panel_layout.setSpacing(5)

        #Título
        title = QLabel("Modificar una categoría")
        title.setObjectName("t1")
        panel_layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Nombre de la categoría
        #Título
        name_label = QLabel("Nombre de la categoría: ")
        name_label.setObjectName("l1")
        panel_layout.addWidget(name_label, alignment=Qt.AlignmentFlag.AlignLeft)

        #Contenedor de texto
        name = QLineEdit()
        name.setText(textlist[1])
        name.setObjectName("addedit")
        name.setPlaceholderText("Kaspersky, ESET, Microsoft, etc.")
        name.setFixedHeight(40)
        name.setMinimumWidth(600)
        name.setMaximumWidth(600)
        name.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        panel_layout.addWidget(name, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Tipo de la categoría
        #Título
        type_label = QLabel("Tipo de la categoría: ")
        type_label.setObjectName("l1")
        panel_layout.addWidget(type_label, alignment=Qt.AlignmentFlag.AlignLeft)

        #Contenedor de texto
        type = QLineEdit()
        type.setText(textlist[2])
        type.setObjectName("addedit")
        type.setPlaceholderText("Individual, Familiar, etc.")
        type.setFixedHeight(40)
        type.setMinimumWidth(600)
        type.setMaximumWidth(600)
        type.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        panel_layout.addWidget(type, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Número de usuarios
        #Título
        numb_label = QLabel("Número de usuarios de la categoría: ")
        numb_label.setObjectName("l1")
        panel_layout.addWidget(numb_label, alignment=Qt.AlignmentFlag.AlignLeft)

        #Contenedor de texto
        numb = QLineEdit()
        numb.setText(str(textlist[3]))
        numb.setObjectName("addedit")
        numb.setPlaceholderText("Insertar número de equipos que pueden usar la licencia a la vez")
        numb.setFixedHeight(40)
        numb.setMinimumWidth(600)
        numb.setMaximumWidth(600)
        numb.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        panel_layout.addWidget(numb, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Descripción
        #Título
        cate_label = QLabel("Descripción de la categoría: ")
        cate_label.setObjectName("l1")
        panel_layout.addWidget(cate_label, alignment=Qt.AlignmentFlag.AlignLeft)

        #Contenedor de texto
        cate = QTextEdit()
        cate.setPlainText(textlist[4])
        cate.setObjectName("addedit")
        cate.setFixedHeight(150)
        cate.setMinimumWidth(600)
        cate.setMaximumWidth(600)
        cate.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        panel_layout.addWidget(cate, alignment=Qt.AlignmentFlag.AlignHCenter)

        #URL de la categoría
        #Título
        url_label = QLabel("URL de la categoría: ")
        url_label.setObjectName("l1")
        panel_layout.addWidget(url_label, alignment=Qt.AlignmentFlag.AlignLeft)

        #Contenedor de texto
        url = QLineEdit()
        url.setText(textlist[5])
        url.setObjectName("addedit")
        url.setPlaceholderText("https://...")
        url.setFixedHeight(40)
        url.setMinimumWidth(600)
        url.setMaximumWidth(600)
        url.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        panel_layout.addWidget(url, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Tiempo de vida de la licencia
        #Título
        per_label = QLabel("Tiempo de activación de la licencia: ")
        per_label.setObjectName("l1")
        panel_layout.addWidget(per_label, alignment=Qt.AlignmentFlag.AlignLeft)

        #Contenedor de texto
        per = QLineEdit()
        per.setText(str(textlist[6]))
        per.setObjectName("addedit")
        per.setPlaceholderText("Inserta el número de meses de vida de la licencia")
        per.setFixedHeight(40)
        per.setMinimumWidth(600)
        per.setMaximumWidth(600)
        per.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        panel_layout.addWidget(per, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Layout para los botones
        action = QHBoxLayout()
        action.setContentsMargins(0, 0, 0, 0)
        action.setAlignment((Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignBottom))
        action.setSpacing(20)

        #Botón de cancelar
        cancel = QPushButton("Cancelar")
        cancel.setObjectName("cancel_btn")
        cancel.setFixedSize(QSize(200, 60))
        action.addWidget(cancel, alignment=Qt.AlignmentFlag.AlignCenter)

        #Función del botón de cancelar
        cancel.clicked.connect(lambda: self.close())

        #Botón de seguir
        after = QPushButton("Modificar")
        after.setObjectName("create_btn")
        after.setFixedSize(QSize(200, 60))
        action.addWidget(after, alignment=Qt.AlignmentFlag.AlignCenter)

        panel_layout.addLayout(action)
        
        def conexion(ide, nombre, tipo, usuarios, descripcion, link, vida):
            name = nombre.text().strip()
            tipe = tipo.text().strip()
            users = usuarios.text().strip()
            desc = descripcion.toPlainText().strip()
            url = link.text().strip()
            temp = vida.text().strip()

            check, message = Categorias.modificar_categoria(ide, name, tipe, users, desc, url, temp)

            if check:
                self.close()
                if on_success is not None:
                    on_success()

        after.clicked.connect(lambda: conexion(ide, name, type, numb, cate, url, per))

    #Modificar usuario
    def crearUser(self, on_success = None):
        # Configuración de la pantalla
        self.setWindowTitle("Registrar un nuevo usuario")

        #Frame que muestra los datos
        panel = QFrame(self)
        panel.setObjectName("createPanel")
        self.add_panel(panel)

        #Layout del panel
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(20, 18, 20, 28)
        panel_layout.setSpacing(5)

        #Título
        title = QLabel("Registrar un nuevo usuario")
        title.setObjectName("t1")
        panel_layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Nombre de usuario
        #Título
        name_label = QLabel("Nombre de usuario: ")
        name_label.setObjectName("l1")
        panel_layout.addWidget(name_label, alignment=Qt.AlignmentFlag.AlignLeft)

        #Contenedor de texto
        name = QLineEdit()
        name.setObjectName("addedit")
        name.setPlaceholderText("NombreX ApellidoX ApellidoX")
        name.setFixedHeight(40)
        name.setMinimumWidth(600)
        name.setMaximumWidth(600)
        name.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        panel_layout.addWidget(name, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Correo de usuario
        #Título
        mail_label = QLabel("Correo de usuario: ")
        mail_label.setObjectName("l1")
        panel_layout.addWidget(mail_label, alignment=Qt.AlignmentFlag.AlignLeft)

        #Contenedor de texto
        mail = QLineEdit()
        mail.setObjectName("addedit")
        mail.setPlaceholderText("correo@example.com")
        mail.setFixedHeight(40)
        mail.setMinimumWidth(600)
        mail.setMaximumWidth(600)
        mail.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        panel_layout.addWidget(mail, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Contraseña del usuario
        #Texto
        pass_text = QLabel("Contraseña del usuario:")
        pass_text.setObjectName("l2")
        panel_layout.addWidget(pass_text, alignment=Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        password = QLineEdit()
        password.setPlaceholderText("••••••••")
        password.setObjectName("addedit")
        password.setFixedHeight(40)
        password.setMinimumWidth(475)
        password.setMaximumWidth(475)
        password.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        password.setTextMargins(0, 0, 50, 0)
        password.setEchoMode(QLineEdit.EchoMode.Password)

        #Botón de privacidad
        show_btn = QPushButton("Mostrar", panel)
        show_btn.setObjectName("show_btn")
        show_btn.setFixedSize(QSize(45, 45))
        #show_return_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "eye.svg"
        #hide_return_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "eye_neg.svg"
        #show_icon = QIcon(str(show_return_path))
        #hide_icon = QIcon(str(hide_return_path))
        #show_btn.setIcon(show_icon)
        #show_btn.setIconSize(QSize(38, 38))

        #Layout de la contraseña (LineEdit)
        password_layout = QGridLayout()
        password_layout.setContentsMargins(0, 0, 0, 0)
        password_layout.setSpacing(0)
        password_layout.addWidget(password, 0, 0)
        password_layout.setAlignment(Qt.AlignmentFlag.AlignRight)
        password_layout.addWidget(
            show_btn,
            0,
            0,
            alignment=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
        )
        panel_layout.addLayout(password_layout)
        show_btn.raise_()

        #Función del botón de privacidad
        def toggle_privacy():
            is_password_hidden = password.echoMode() == QLineEdit.EchoMode.Password
            password.setEchoMode(
                QLineEdit.EchoMode.Normal if is_password_hidden else QLineEdit.EchoMode.Password
            )
            #show_btn.setIcon(show_icon if is_password_hidden else hide_icon)
            show_btn.setText("Mostrar" if is_password_hidden else "Ocultar")

        show_btn.clicked.connect(toggle_privacy)

        #Confirmar contraseña
        #Texto
        conf_text = QLabel("Confirmar contraseña:")
        conf_text.setObjectName("l2")
        panel_layout.addWidget(conf_text, alignment=Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        confirm = QLineEdit()
        confirm.setPlaceholderText("••••••••")
        confirm.setObjectName("addedit")
        confirm.setFixedHeight(40)
        confirm.setMinimumWidth(475)
        confirm.setMaximumWidth(475)
        confirm.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        confirm.setTextMargins(0, 0, 50, 0)
        confirm.setEchoMode(QLineEdit.EchoMode.Password)

        #Botón de privacidad
        conf_show_btn = QPushButton("Mostrar", panel)
        conf_show_btn.setObjectName("show_btn")
        conf_show_btn.setFixedSize(QSize(45, 45))

        #Layout de la contraseña (LineEdit)
        confirm_layout = QGridLayout()
        confirm_layout.setContentsMargins(0, 0, 0, 0)
        confirm_layout.setSpacing(0)
        confirm_layout.addWidget(confirm, 0, 0)
        confirm_layout.setAlignment(Qt.AlignmentFlag.AlignRight)
        confirm_layout.addWidget(
            conf_show_btn,
            0,
            0,
            alignment=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
        )
        panel_layout.addLayout(confirm_layout)
        conf_show_btn.raise_()

        #Función del botón de privacidad
        def confirm_toggle_privacy():
            is_password_hidden = confirm.echoMode() == QLineEdit.EchoMode.Password
            confirm.setEchoMode(
                QLineEdit.EchoMode.Normal if is_password_hidden else QLineEdit.EchoMode.Password
            )
            #confshow_btn.setIcon(show_icon if is_password_hidden else hide_icon)
            conf_show_btn.setText("Mostrar" if is_password_hidden else "Ocultar")

        conf_show_btn.clicked.connect(confirm_toggle_privacy)

        #Texto de error (por si algo pasa)
        error = QLabel()
        error.setObjectName("err_text")
        panel_layout.addWidget(error)

        #Layout para los botones
        action = QHBoxLayout()
        action.setContentsMargins(0, 0, 0, 0)
        action.setAlignment((Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignBottom))
        action.setSpacing(20)

        #Botón de cancelar
        cancel = QPushButton("Cancelar")
        cancel.setObjectName("cancel_btn")
        cancel.setFixedSize(QSize(200, 60))
        action.addWidget(cancel, alignment=Qt.AlignmentFlag.AlignCenter)

        #Función del botón de cancelar
        cancel.clicked.connect(lambda: self.close())

        #Botón de seguir
        after = QPushButton("Crear")
        after.setObjectName("create_btn")
        after.setFixedSize(QSize(200, 60))
        action.addWidget(after, alignment=Qt.AlignmentFlag.AlignCenter)

        panel_layout.addLayout(action)

        #Función para el botón de seguir
        def conexion(nombre, correo, contrasena, confirmar, error):
            name = nombre.text().strip()
            mail = correo.text().strip()
            passw = contrasena.text().strip()
            conf = confirmar.text().strip()

            check = Administracion.registrar(name, mail, passw, conf, error)

            if check:
                self.close()
                if on_success is not None:
                    on_success()

        after.clicked.connect(lambda: conexion(name, mail, password, confirm, error))

    #Crear categoría de licencia
    def modificarUser(self, ide, on_success = None):
        # Configuración de la pantalla
        self.setWindowTitle("Modificar un usuario")

        #Función para extraer los datos del usuario a modificar
        _, textlist = Administracion.usuario_específico(ide)

        #Frame que muestra los datos
        panel = QFrame(self)
        panel.setObjectName("modifyPanel")
        self.add_panel(panel)

        #Layout del panel
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(20, 18, 20, 28)
        panel_layout.setSpacing(5)

        #Título
        title = QLabel("Modificar un usuario")
        title.setObjectName("t1")
        panel_layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Nombre de usuario
        #Título
        name_label = QLabel("Nombre de usuario: ")
        name_label.setObjectName("l1")
        panel_layout.addWidget(name_label, alignment=Qt.AlignmentFlag.AlignLeft)

        #Contenedor de texto
        name = QLineEdit()
        name.setText(textlist[1])
        name.setObjectName("addedit")
        name.setPlaceholderText("NombreX ApellidoX ApellidoX")
        name.setFixedHeight(40)
        name.setMinimumWidth(600)
        name.setMaximumWidth(600)
        name.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        panel_layout.addWidget(name, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Correo de usuario
        #Título
        mail_label = QLabel("Correo de usuario: ")
        mail_label.setObjectName("l1")
        panel_layout.addWidget(mail_label, alignment=Qt.AlignmentFlag.AlignLeft)

        #Contenedor de texto
        mail = QLineEdit()
        mail.setText(textlist[2])
        mail.setObjectName("addedit")
        mail.setPlaceholderText("correo@example.com")
        mail.setFixedHeight(40)
        mail.setMinimumWidth(600)
        mail.setMaximumWidth(600)
        mail.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        panel_layout.addWidget(mail, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Layout para los botones
        action = QHBoxLayout()
        action.setContentsMargins(0, 0, 0, 0)
        action.setAlignment((Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignBottom))
        action.setSpacing(20)

        #Botón de cancelar
        cancel = QPushButton("Cancelar")
        cancel.setObjectName("cancel_btn")
        cancel.setFixedSize(QSize(200, 60))
        action.addWidget(cancel, alignment=Qt.AlignmentFlag.AlignCenter)

        #Función del botón de cancelar
        cancel.clicked.connect(lambda: self.close())

        #Botón de seguir
        after = QPushButton("Modificar")
        after.setObjectName("create_btn")
        after.setFixedSize(QSize(200, 60))
        action.addWidget(after, alignment=Qt.AlignmentFlag.AlignCenter)

        panel_layout.addLayout(action)
        
        #Función del botón de seguir
        def conexion(nombre, correo, admin):
            name = nombre.text().strip()
            mail = correo.text().strip()

            check, message = Administracion.modificar_usuario(ide, name, mail, admin)

            if check:
                self.close()
                if on_success is not None:
                    on_success()

        after.clicked.connect(lambda: conexion(name, mail, textlist[3]))


    #Cambiar contraseña
    def cambiarContrasena(self, ide, on_success = None):
        # Configuración de la pantalla
        self.setWindowTitle("Cambiar contraseña de un usuario")

        #Frame que muestra los datos
        panel = QFrame(self)
        panel.setObjectName("changePanel")
        self.add_panel(panel)

        #Layout del panel
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(20, 18, 20, 28)
        panel_layout.setSpacing(5)

        #Título
        title = QLabel("Cambiar contraseña")
        title.setObjectName("t1")
        panel_layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignHCenter)

        #Contraseña del usuario
        #Texto
        pass_text = QLabel("Contraseña del usuario:")
        pass_text.setObjectName("l2")
        panel_layout.addWidget(pass_text, alignment=Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        password = QLineEdit()
        password.setPlaceholderText("••••••••")
        password.setObjectName("addedit")
        password.setFixedHeight(40)
        password.setMinimumWidth(475)
        password.setMaximumWidth(475)
        password.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        password.setTextMargins(0, 0, 50, 0)
        password.setEchoMode(QLineEdit.EchoMode.Password)

        #Botón de privacidad
        show_btn = QPushButton("Mostrar", panel)
        show_btn.setObjectName("show_btn")
        show_btn.setFixedSize(QSize(45, 45))
        #show_return_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "eye.svg"
        #hide_return_path = Path(__file__).resolve().parent.parent / "resources" / "svg" / "eye_neg.svg"
        #show_icon = QIcon(str(show_return_path))
        #hide_icon = QIcon(str(hide_return_path))
        #show_btn.setIcon(show_icon)
        #show_btn.setIconSize(QSize(38, 38))

        #Layout de la contraseña (LineEdit)
        password_layout = QGridLayout()
        password_layout.setContentsMargins(0, 0, 0, 0)
        password_layout.setSpacing(0)
        password_layout.addWidget(password, 0, 0)
        password_layout.setAlignment(Qt.AlignmentFlag.AlignRight)
        password_layout.addWidget(
            show_btn,
            0,
            0,
            alignment=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
        )
        panel_layout.addLayout(password_layout)
        show_btn.raise_()

        #Función del botón de privacidad
        def toggle_privacy():
            is_password_hidden = password.echoMode() == QLineEdit.EchoMode.Password
            password.setEchoMode(
                QLineEdit.EchoMode.Normal if is_password_hidden else QLineEdit.EchoMode.Password
            )
            #show_btn.setIcon(show_icon if is_password_hidden else hide_icon)
            show_btn.setText("Mostrar" if is_password_hidden else "Ocultar")

        show_btn.clicked.connect(toggle_privacy)

        #Confirmar contraseña
        #Texto
        conf_text = QLabel("Confirmar contraseña:")
        conf_text.setObjectName("l2")
        panel_layout.addWidget(conf_text, alignment=Qt.AlignmentFlag.AlignLeft)

        #LineEdit
        confirm = QLineEdit()
        confirm.setPlaceholderText("••••••••")
        confirm.setObjectName("addedit")
        confirm.setFixedHeight(40)
        confirm.setMinimumWidth(475)
        confirm.setMaximumWidth(475)
        confirm.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        confirm.setTextMargins(0, 0, 50, 0)
        confirm.setEchoMode(QLineEdit.EchoMode.Password)

        #Botón de privacidad
        conf_show_btn = QPushButton("Mostrar", panel)
        conf_show_btn.setObjectName("show_btn")
        conf_show_btn.setFixedSize(QSize(45, 45))

        #Layout de la contraseña (LineEdit)
        confirm_layout = QGridLayout()
        confirm_layout.setContentsMargins(0, 0, 0, 0)
        confirm_layout.setSpacing(0)
        confirm_layout.addWidget(confirm, 0, 0)
        confirm_layout.setAlignment(Qt.AlignmentFlag.AlignRight)
        confirm_layout.addWidget(
            conf_show_btn,
            0,
            0,
            alignment=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
        )
        panel_layout.addLayout(confirm_layout)
        conf_show_btn.raise_()

        #Función del botón de privacidad
        def confirm_toggle_privacy():
            is_password_hidden = confirm.echoMode() == QLineEdit.EchoMode.Password
            confirm.setEchoMode(
                QLineEdit.EchoMode.Normal if is_password_hidden else QLineEdit.EchoMode.Password
            )
            #confshow_btn.setIcon(show_icon if is_password_hidden else hide_icon)
            conf_show_btn.setText("Mostrar" if is_password_hidden else "Ocultar")

        conf_show_btn.clicked.connect(confirm_toggle_privacy)

        #Texto de error (por si algo pasa)
        error = QLabel()
        error.setObjectName("err_text")
        panel_layout.addWidget(error)

        #Layout para los botones
        action = QHBoxLayout()
        action.setContentsMargins(0, 0, 0, 0)
        action.setAlignment((Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignBottom))
        action.setSpacing(20)

        #Botón de cancelar
        cancel = QPushButton("Cancelar")
        cancel.setObjectName("cancel_btn")
        cancel.setFixedSize(QSize(200, 60))
        action.addWidget(cancel, alignment=Qt.AlignmentFlag.AlignCenter)

        #Función del botón de cancelar
        cancel.clicked.connect(lambda: self.close())

        #Botón de seguir
        after = QPushButton("Cambiar")
        after.setObjectName("create_btn")
        after.setFixedSize(QSize(200, 60))
        action.addWidget(after, alignment=Qt.AlignmentFlag.AlignCenter)

        panel_layout.addLayout(action)
        
        #Función del botón de seguir
        def conexion(contrasena, confirmar, error):
            passw = contrasena.text().strip()
            conf = confirmar.text().strip()

            check = Administracion.cambiar_contrasena(ide, passw, conf, error)

            if check:
                self.close()
                if on_success is not None:
                    on_success()

        after.clicked.connect(lambda: conexion(password, confirm, error))
