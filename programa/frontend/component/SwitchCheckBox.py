#Imports
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QCheckBox


class SwitchCheckBox(QCheckBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(58, 36)

    def hitButton(self, pos):
        return self.rect().contains(pos)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        track = QRectF(2, 3, 54, 30)
        if not self.isEnabled():
            track_color = QColor("#D1D5DB")
        elif self.isChecked():
            track_color = QColor("#0963AF" if not self.underMouse() else "#074B86")
        else:
            track_color = QColor("#AAB4C0" if not self.underMouse() else "#8995A3")

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(track_color)
        painter.drawRoundedRect(track, 15, 15)

        thumb_x = 30 if self.isChecked() else 6
        thumb_color = QColor("#FFFFFF" if self.isEnabled() else "#F3F4F6")
        painter.setBrush(thumb_color)
        painter.drawEllipse(QRectF(thumb_x, 7, 22, 22))

        if self.hasFocus():
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor("#1C6DD6"), 2))
            painter.drawRoundedRect(track.adjusted(-1, -1, 1, 1), 16, 16)