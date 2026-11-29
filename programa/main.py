from PySide6.QtWidgets import QApplication, QMainWindow  # type: ignore[import-not-found]
#from frontend.start import Interface
from frontend.menu import Interfaz

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        Interfaz(self)
        #Interface(self)

if __name__ == "__main__":
    app = QApplication([])
    window = MainWindow()
    window.show()
    app.exec()