from PySide6.QtWidgets import QComboBox


class SelectComboBox(QComboBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setProperty("popupOpen", False)

    def showPopup(self):
        super().showPopup()
        self._set_popup_open(True)

    def hidePopup(self):
        super().hidePopup()
        self._set_popup_open(False)

    def _set_popup_open(self, is_open):
        self.setProperty("popupOpen", is_open)
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()