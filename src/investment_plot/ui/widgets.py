from __future__ import annotations

from PySide6.QtCore import QRect, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QComboBox, QStyle


class DropdownComboBox(QComboBox):
    """Combo box with a stable field treatment and native arrow icon."""

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt API name
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        enabled = self.isEnabled()
        focused = self.hasFocus()
        hovered = self.underMouse() and enabled
        outer = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        radius = 5.0
        button_width = 36.0
        button_left = outer.right() - button_width

        background = QColor("#ffffff" if enabled else "#f2f5f7")
        button_background = QColor(
            "#edf4fb" if focused or hovered else "#f7f9fb"
        )
        if not enabled:
            button_background = QColor("#edf0f3")
        border = QColor("#2f69c9" if focused else "#afbecc")
        if not enabled:
            border = QColor("#d5dde5")

        shape = QPainterPath()
        shape.addRoundedRect(outer, radius, radius)
        painter.fillPath(shape, background)
        painter.save()
        painter.setClipPath(shape)
        painter.fillRect(
            QRectF(button_left, outer.top(), button_width + 1.0, outer.height()),
            button_background,
        )
        painter.restore()

        painter.setPen(QPen(QColor("#d5dde6" if enabled else "#dfe4e9"), 1))
        painter.drawLine(
            int(button_left),
            int(outer.top() + 1),
            int(button_left),
            int(outer.bottom() - 1),
        )

        text_color = QColor("#20384f" if enabled else "#98a3ad")
        if self.currentIndex() < 0 or self.currentData() == "":
            text_color = QColor("#8796a5" if enabled else "#a5afb8")
        text_rect = QRectF(
            outer.left() + 11,
            outer.top(),
            max(0.0, button_left - outer.left() - 20),
            outer.height(),
        )
        text = self.fontMetrics().elidedText(
            self.currentText(),
            Qt.TextElideMode.ElideRight,
            int(text_rect.width()),
        )
        painter.setPen(text_color)
        painter.drawText(
            text_rect,
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            text,
        )

        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(border, 1))
        painter.drawPath(shape)

        button_rect = QRect(
            int(button_left),
            0,
            int(button_width),
            self.height(),
        )
        icon_rect = QRect(0, 0, 11, 11)
        icon_rect.moveCenter(button_rect.center())
        icon_mode = QIcon.Mode.Normal if self.isEnabled() else QIcon.Mode.Disabled
        self.style().standardIcon(QStyle.StandardPixmap.SP_ArrowDown).paint(
            painter,
            icon_rect,
            Qt.AlignmentFlag.AlignCenter,
            icon_mode,
            QIcon.State.Off,
        )
