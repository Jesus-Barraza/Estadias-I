from pathlib import Path
from PySide6.QtGui import QIcon  # type: ignore[import-not-found]
from PySide6.QtWidgets import QApplication, QMainWindow  # type: ignore[import-not-found]
#from frontend.start import Interface
from frontend.menu import Interfaz

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.Interface = Interfaz(self)
        #self.interface = Interface(self)

if __name__ == "__main__":
    app = QApplication([])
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
    app.exec()