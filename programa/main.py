from PySide6.QtWidgets import QApplication, QMainWindow  # type: ignore[import-not-found]
from frontend.start import Interface

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        Interface(self)

if __name__ == "__main__":
    app = QApplication([])
    window = MainWindow()
    window.show()
    app.exec()