from pathlib import Path
import sys
import traceback
from PySide6.QtCore import QSize  # type: ignore[import-not-found]
from PySide6.QtGui import QIcon  # type: ignore[import-not-found]
from PySide6.QtWidgets import (  # type: ignore[import-not-found]
    QApplication,
    QMainWindow,
    QMessageBox,
)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        from frontend.start import Interface
        #from frontend.menu import Interfaz

        self.interface = Interface(self)
        #self.Interface = Interfaz(self)

#Si hay errores de inicialización del programa
def _show_startup_error(error, details):
    dialog = QMessageBox()
    icon_path = Path(__file__).resolve().parent / "resources" / "svg" / "critical.svg"
    icon = QIcon(str(icon_path))
    pixmap = icon.pixmap(QSize(48, 48))
    if pixmap.isNull():
        dialog.setIcon(QMessageBox.Icon.Critical)
    else:
        dialog.setIconPixmap(pixmap)

    dialog.setWindowTitle("Error al iniciar el programa")
    dialog.setText("No fue posible iniciar la aplicación.")
    dialog.setInformativeText(f"{type(error).__name__}: {error}")
    dialog.setDetailedText(details)
    dialog.setStandardButtons(QMessageBox.StandardButton.Ok)
    dialog.exec()

#La función principal de main
def main():
    try:
        app = QApplication([])
    except Exception:
        print(traceback.format_exc(), file=sys.stderr)
        return 1

    try:
        app.setApplicationName("Programa_de_licencias")
        app.setOrganizationDomain("PCZone")

        icon_path = Path(__file__).resolve().parent / "resources" / "project_icon.ico"
        if not icon_path.is_file():
            raise FileNotFoundError(f"No se encontró el icono del programa: {icon_path}")

        program_icon = QIcon(str(icon_path))
        if program_icon.isNull():
            raise RuntimeError(f"No se pudo cargar el icono del programa: {icon_path}")

        app.setWindowIcon(program_icon)
        window = MainWindow()
        window.setWindowIcon(program_icon)
        window.show()
    except Exception as error:
        details = traceback.format_exc()
        print(details, file=sys.stderr)
        _show_startup_error(error, details)
        return 1

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())