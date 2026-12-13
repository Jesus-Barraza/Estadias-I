#Importaciones
import logging
import subprocess
from pathlib import Path
from PySide6.QtCore import QEvent, QSettings, QSize, Qt, QStandardPaths, QThread, QUrl, Signal
from PySide6.QtGui import QDesktopServices, QIcon
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)
from ..model.github_funct import Actualizador
from config import APP_VERSION

#Funciones del modo oscuro
def dark_mode_enabled():
    return QSettings().value("appearance/dark_mode", False, type=bool)

def apply_theme(enabled):
    style_name = "update_dark.qss" if enabled else "update.qss"
    return Path(__file__).resolve().parent.parent / "style" / style_name


class _UpdateWorker(QThread):
    succeeded = Signal(object)
    failed = Signal(str)

    def __init__(self, updater, operation, destination=None, parent=None):
        super().__init__(parent)
        self.updater = updater
        self.operation = operation
        self.destination = destination

    def run(self):
        try:
            if self.operation == "check":
                result = self.updater.comprobar_actualizacion()
            else:
                result = self.updater.descargar_actualizacion(self.destination)
        except Exception as error:
            self.failed.emit(str(error))
        else:
            self.succeeded.emit(result)


class ActualizarPantalla(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.setObjectName("subscreenOverlay")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.min_size = (630, 430)
        self.max_size = (950, 650)
        self._worker = None
        self._updater = Actualizador()
        self._release = None
        self._downloaded_path = None
        self._close_after_worker = False
        self._show_result = False
        self._panel_created = False

        style_path = apply_theme(dark_mode_enabled())
        self.setStyleSheet(style_path.read_text(encoding="utf-8"))

        self.overlay_layout = QVBoxLayout(self)
        self.overlay_layout.setContentsMargins(0, 0, 0, 0)
        self.overlay_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        parent.installEventFilter(self)

    #Evento de la función
    def eventFilter(self, watched, event):
        if watched is self.parentWidget() and event.type() == QEvent.Type.Resize:
            self.setGeometry(watched.rect())
        return super().eventFilter(watched, event)

    #Añadir panel
    def add_panel(self, panel):
        panel.setMinimumSize(*self.min_size)
        panel.setMaximumSize(*self.max_size)
        self.overlay_layout.addWidget(panel, alignment=Qt.AlignmentFlag.AlignCenter)

    #Comporbación de inicio
    def comprobar_al_inicio(self):
        self._show_result = False
        self._start_worker("check")

    #Comprobación manual
    def comprobar_manualmente(self):
        self._show_result = True
        self._show_overlay()
        self._render("Buscando actualizaciones...")
        self.action_button.setText("Buscando...")
        self.action_button.setEnabled(False)
        self._start_worker("check")

    #El worker de inicio
    def _start_worker(self, operation, destination=None):
        if self._worker is not None and self._worker.isRunning():
            return

        worker = _UpdateWorker(self._updater, operation, destination, self)
        worker.succeeded.connect(
            lambda result, active_worker=worker: self._on_success(
                active_worker, operation, result
            )
        )
        worker.failed.connect(
            lambda message, active_worker=worker: self._on_error(
                active_worker, message
            )
        )
        worker.finished.connect(
            lambda active_worker=worker: self._on_worker_finished(active_worker)
        )
        self._worker = worker
        worker.start()

    #Cuando el worker finalize
    def _on_worker_finished(self, worker):
        should_close = self._worker is worker and self._close_after_worker
        if self._worker is worker:
            self._worker = None
        worker.deleteLater()
        if should_close:
            self._close_after_worker = False
            self.window().close()

    #Yo el exitoso (????????)
    def _on_success(self, worker, operation, result):
        if worker is not self._worker:
            return

        if operation == "check":
            self._release = result
            if result is not None:
                self._show_result = True
                self._show_overlay()
                self._render_release(result)
            elif self._show_result:
                self._render_status(
                    "GitHub no reportó una versión más reciente para este programa."
                )
            else:
                self.hide()
            return

        self._downloaded_path = Path(result)
        try:
            subprocess.Popen(
                [str(self._downloaded_path)],
                cwd=str(self._downloaded_path.parent),
            )
        except OSError as error:
            self.status_label.setText(
                f"El instalador se descargó, pero no se pudo iniciar:\n{error}"
            )
            self.action_button.setText("Abrir carpeta de descarga")
            self.action_button.setEnabled(True)
            return

        self.status_label.setText("Instalador iniciado. Cerrando la aplicación...")
        self.action_button.setEnabled(False)
        self._close_after_worker = True

    #Si hay un error
    def _on_error(self, worker, message):
        if worker is not self._worker:
            return

        if not self._show_result:
            logging.warning("No se pudo comprobar actualizaciones: %s", message)
            self.hide()
            return

        self._show_overlay()
        self._render_status(f"No se pudo completar la operación:\n{message}")
        self.action_button.setText(
            "Reintentar descarga" if self._release else "Buscar de nuevo"
        )
        self.action_button.setEnabled(True)

    #Mostrar los compoenntes
    def _show_overlay(self):
        if not self._panel_created:
            self._render("Buscando actualizaciones...")
        self.setGeometry(self.parentWidget().rect())
        self.show()
        self.raise_()

    #Renderizado
    def _render(self, status):
        if self._panel_created:
            self.status_label.setText(status)
            return

        self.setWindowTitle("Actualización del programa")

        #Frame que muestra los datos
        panel = QFrame(self)
        panel.setObjectName("update")
        self.add_panel(panel)

        #Layout del panel
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(20, 18, 20, 28)
        panel_layout.setSpacing(10)

        #Botón de retorno
        back_button = QPushButton(panel)
        back_button.setObjectName("back_btn")
        back_button.setFixedSize(QSize(40, 40))
        back_path = (
            Path(__file__).resolve().parents[2]
            / "resources"
            / "svg"
            / "back_arrow.svg"
        )
        back_button.setIcon(QIcon(str(back_path)))
        back_button.setIconSize(QSize(35, 35))
        back_button.setToolTip("Volver")
        back_button.clicked.connect(self.close)

        #Frame del texto superior
        upper_frame = QFrame(panel)
        upper_frame.setObjectName("upper_update")

        #Contenido de encabezado
        upper_layout = QVBoxLayout(upper_frame)
        upper_layout.setContentsMargins(5, 10, 5, 10)
        upper_layout.setSpacing(5)
        upper_layout.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        #Encabezado alto
        title = QLabel("Actualización del programa de licencias")
        title.setObjectName("t2")
        upper_layout.addWidget(title)

        #Versión del programa
        version = QLabel(f"Versión instalada: {APP_VERSION}")
        version.setObjectName("t1")
        upper_layout.addWidget(version)

        #Layout del cabezero
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)
        header_layout.addWidget(back_button, alignment=Qt.AlignmentFlag.AlignTop)
        header_layout.addWidget(upper_frame, 1)
        panel_layout.addLayout(header_layout)

        #Descripción y contenido
        description_frame = QFrame(panel)
        description_frame.setObjectName("desc_update")
        description_layout = QVBoxLayout(description_frame)
        description_layout.setContentsMargins(10, 7, 10, 7)
        description_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        #Texto de descripción
        self.status_label = QLabel(status, description_frame)
        self.status_label.setObjectName("p1")
        self.status_label.setTextFormat(Qt.TextFormat.PlainText)
        self.status_label.setWordWrap(True)
        description_layout.addWidget(
            self.status_label,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )
        panel_layout.addWidget(description_frame, 1)

        #Botón para actualizar
        self.action_button = QPushButton("Buscar de nuevo", panel)
        self.action_button.setObjectName("version_btn")
        self.action_button.setFixedWidth(390)

        #Función del botón
        self.action_button.clicked.connect(self._on_action_clicked)
        panel_layout.addWidget(
            self.action_button,
            alignment=Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom,
        )
        self._panel_created = True

    #Sacar el renderizado
    def _render_release(self, release):
        self._render("")
        version = self.findChild(QLabel, "t1")
        if version is not None:
            version.setText(f"Versión instalada: {APP_VERSION}  |  Disponible: {release['version']}")

        #Sacar la información de la descripción
        description = release.get("descripcion") or "Sin descripción."
        release_name = release.get("nombre")
        if release_name:
            description = f"{release_name}\n\n{description}"
        self.status_label.setText(description)
        self.action_button.setText("Descargar actualización")
        self.action_button.setEnabled(True)

    #Status del render
    def _render_status(self, status):
        self._render(status)
        self.status_label.setText(status)
        self.action_button.setText(
            "Reintentar descarga" if self._release else "Buscar de nuevo"
        )
        self.action_button.setEnabled(True)

    #Cuando se le hace click al programa
    def _on_action_clicked(self):
        if self._worker is not None and self._worker.isRunning():
            return

        #Abre el URL
        if self._downloaded_path is not None:
            QDesktopServices.openUrl(
                QUrl.fromLocalFile(str(self._downloaded_path.parent))
            )
            return

        #Mostrar actualizaciones
        if self._release is None:
            self._show_result = True
            self._render_status("Buscando actualizaciones...")
            self.action_button.setText("Buscando...")
            self.action_button.setEnabled(False)
            self._start_worker("check")
            return

        #Descargas
        downloads = QStandardPaths.writableLocation(
            QStandardPaths.StandardLocation.DownloadLocation
        )
        destination = Path(downloads or (Path.home() / "Downloads"))
        destination /= "Programa-de-Licencias"
        self.status_label.setText("Descargando y verificando el instalador...")
        self.action_button.setText("Descargando...")
        self.action_button.setEnabled(False)
        self._start_worker("download", destination)
