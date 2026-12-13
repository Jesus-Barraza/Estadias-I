#Importaciones
from enum import Enum
from PySide6.QtCore import QSettings, QSize
from PySide6.QtWidgets import QMessageBox, QWidget
from PySide6.QtGui import QIcon, QPixmap
from pathlib import Path

#Función para determinar el modo oscuro
def dark_mode_enabled():
    return QSettings().value("appearance/dark_mode", False, type=bool)

def apply_theme(enabled):
    style_name = "message_dark.qss" if enabled else "message.qss"
    return Path(__file__).resolve().parent.parent / "style" / style_name

#Tipo de alerta
class AlertType(Enum):
    INFORMATION = "information"
    WARNING = "warning"
    ERROR = "error"

#Acción de alerta
class AlertAction(Enum):
    OK = "OK"
    ACCEPT = "Aceptar"
    CANCEL = "Cancelar"

#La alerta
class Alert(QMessageBox):
    #Inicializador
    def __init__(
        self,
        parent: QWidget | None = None,
        type: str = "",
        title: str = "",
        message: str = "",
        alert_type: AlertType = AlertType.INFORMATION,
        actions: tuple[AlertAction, ...] = (AlertAction.OK,),
    ):
        super().__init__(parent)

        #Título, mensaje y objeto
        self.setWindowTitle(type)
        self.setText(title)
        self.setInformativeText(message)
        self.setObjectName(self._name_component(alert_type))

        pixmap = self._icon_pixmap(alert_type)
        if pixmap.isNull():
            self.setIcon(self._icon_for(alert_type))
        else:
            self.setIconPixmap(pixmap)

        #Hacer el setup de los botones
        self._action_buttons = {}
        first_button = None
        for action in actions:
            role = (
                QMessageBox.ButtonRole.AcceptRole
                if action in (AlertAction.OK, AlertAction.ACCEPT)
                else QMessageBox.ButtonRole.RejectRole
            )
            button = self.addButton(action.value, role)
            button.setObjectName(self._name_button(action))
            self._action_buttons[button] = action
            if first_button is None:
                first_button = button

        #Botón de default
        if first_button is not None:
            self.setDefaultButton(first_button)

        #Estilo
        qss = apply_theme(dark_mode_enabled()).read_text("utf-8")
        self.setStyleSheet(qss)

    #Alt - Ícono de los mensajes
    @staticmethod
    def _icon_for(alert_type: AlertType) -> QMessageBox.Icon:
        return {
            AlertType.INFORMATION: QMessageBox.Icon.Information,
            AlertType.WARNING: QMessageBox.Icon.Warning,
            AlertType.ERROR: QMessageBox.Icon.Critical,
        }[alert_type]

    #Ícono de los mensajes
    @staticmethod
    def _icon_pixmap(alert_type: AlertType):
        icon_names = {
            AlertType.INFORMATION: "info.svg",
            AlertType.WARNING: "warn.svg",
            AlertType.ERROR: "err.svg",
        }

        icon_path = (
            Path(__file__).resolve().parents[2]
            / "resources"
            / "svg"
            / icon_names[alert_type]
        )

        icon = QIcon(str(icon_path))
        pixmap = icon.pixmap(QSize(48, 48))

        return pixmap

    #Nombramiento del componente para modificar la apariencia
    @staticmethod
    def _name_component(alert_type: AlertType):
        name_component = {
            AlertType.INFORMATION: "info_msg",
            AlertType.WARNING: "warn_msg",
            AlertType.ERROR: "err_msg",
        }

        return name_component[alert_type]

    #Nombramiento del botón
    @staticmethod
    def _name_button(button_type: AlertAction):
        name_button = {
            AlertAction.ACCEPT: "acc_btn",
            AlertAction.CANCEL: "can_btn",
            AlertAction.OK: "ok_btn",
        }

        return name_button[button_type]

    #Función del botón
    def exec(self) -> AlertAction:
        super().exec()
        clicked_button = self.clickedButton()
        return self._action_buttons.get(clicked_button, AlertAction.CANCEL)

    #Alerta tipo información
    @classmethod
    def information(
        cls,
        parent: QWidget | None,
        type: str,
        title: str,
    ) -> AlertAction:
        alert = cls(
            parent,
            type,
            title,
            AlertType.INFORMATION,
            (AlertAction.OK,),
        )
        return alert.exec()

    #Alerta tipo advertencia
    @classmethod
    def warning(
        cls,
        parent: QWidget | None,
        type: str,
        title: str,
    ) -> AlertAction:
        alert = cls(
            parent,
            type,
            title,
            AlertType.WARNING,
            (AlertAction.ACCEPT, AlertAction.CANCEL),
        )
        return alert.exec()

    #Alerta tipo error
    @classmethod
    def error(
        cls,
        parent: QWidget | None,
        type: str,
        title: str,
    ) -> AlertAction:
        alert = cls(
            parent,
            type,
            title,
            AlertType.ERROR,
            (AlertAction.OK,),
        )
        return alert.exec()