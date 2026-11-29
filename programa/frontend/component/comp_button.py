from PySide6.QtCore import QRect, QSize, Qt  # type: ignore[import-not-found]
from PySide6.QtGui import QIcon, QPalette  # type: ignore[import-not-found]
from PySide6.QtWidgets import (
    QStyle,
    QStyleOptionToolButton,
    QStylePainter,
    QToolButton,
)  # type: ignore[import-not-found]


class CompactIconTextButton(QToolButton):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(QSize(80, 80))

    def paintEvent(self, _event):
        option = QStyleOptionToolButton()
        self.initStyleOption(option)
        icon = self.icon()
        text = self.text()
        option.icon = QIcon()
        option.text = ""

        painter = QStylePainter(self)
        painter.drawComplexControl(QStyle.ComplexControl.CC_ToolButton, option)
        text_font = self.font()
        painter.setFont(text_font)
        font_metrics = painter.fontMetrics()
        available_text_width = max(1, self.width() - 8)
        text_width = font_metrics.horizontalAdvance(text)
        if text_width > available_text_width:
            scale = available_text_width / text_width
            if text_font.pixelSize() > 0:
                text_font.setPixelSize(
                    max(1, int(text_font.pixelSize() * scale))
                )
            elif text_font.pointSizeF() > 0:
                text_font.setPointSizeF(
                    max(1, text_font.pointSizeF() * scale)
                )
            painter.setFont(text_font)
            font_metrics = painter.fontMetrics()

        icon_size = self.iconSize()
        content_height = icon_size.height() + 4 + font_metrics.height()
        icon_top = max(0, (self.height() - content_height) // 2)
        icon_rect = QRect(
            (self.width() - icon_size.width()) // 2,
            icon_top,
            icon_size.width(),
            icon_size.height(),
        )

        icon_mode = QIcon.Mode.Normal if self.isEnabled() else QIcon.Mode.Disabled
        icon_state = QIcon.State.On if self.isChecked() else QIcon.State.Off
        icon.paint(painter, icon_rect, Qt.AlignmentFlag.AlignCenter, icon_mode, icon_state)

        text_rect = QRect(
            0,
            icon_rect.bottom() + 5,
            self.width(),
            font_metrics.height(),
        )
        color_group = (
            QPalette.ColorGroup.Active
            if self.isEnabled()
            else QPalette.ColorGroup.Disabled
        )
        painter.setPen(self.palette().color(color_group, QPalette.ColorRole.ButtonText))
        painter.drawText(
            text_rect,
            Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter,
            text,
        )