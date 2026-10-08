from PySide6.QtWidgets import QApplication, QWidget  # type: ignore[import-not-found]
from frontend.helloworld import *

class App():
    def __init__ (self, ventana):
        Interface(ventana)

if __name__ == "__main__":
    app = QApplication([])
    window = QWidget()
    session = App(window)
    window.show()
    app.exec()