from PySide6.QtWidgets import QLabel, QWidget  # type: ignore[import-not-found]

class Interface():
    def __init__(self, window):
        window.setWindowTitle("PySide6 Demo")
        window.setGeometry(100, 100, 280, 80)
        self.helloworld(window)


    def helloworld(self, window):
        hello = QLabel("<h1>Hola, Mundo!</h1>", parent=window)
        hello.move(60, 15)