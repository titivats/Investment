from __future__ import annotations

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QResizeEvent
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QStyle,
    QToolButton,
    QVBoxLayout,
)

from investment_plot.ui.canvas import LayoutView


class WorkspacePanel(QFrame):
    update_line_requested = Signal()
    edit_line_requested = Signal()
    remove_line_requested = Signal()
    cancel_line_requested = Signal()
    remove_selected_requested = Signal()
    export_powerpoint_requested = Signal()
    export_excel_requested = Signal()

    COMPACT_WIDTH = 1080

    def __init__(self, layout_view: LayoutView) -> None:
        super().__init__()
        self.setObjectName("workspacePanel")
        self.layout_view = layout_view
        self._compact: bool | None = None

        self.title = QLabel("Production Layout")
        self.title.setObjectName("sectionTitle")
        self.title.setFixedWidth(144)

        self.line_name_input = QLineEdit("Line 1")
        self.line_name_input.setObjectName("lineNameInput")
        self.line_name_input.setPlaceholderText("Production line name")
        self.line_name_input.setToolTip("Name of the active production line")

        self.update_line_button = self._button(
            "Apply Line",
            QStyle.StandardPixmap.SP_DialogApplyButton,
            self.update_line_requested,
            width=104,
            object_name="primaryButton",
            tooltip="Apply this name or create a new production line",
        )
        self.edit_line_button = self._button(
            "Rename",
            None,
            self.edit_line_requested,
            width=74,
            tooltip="Rename the selected production line",
        )
        self.cancel_line_button = self._button(
            "",
            QStyle.StandardPixmap.SP_DialogCancelButton,
            self.cancel_line_requested,
            width=36,
            object_name="iconButton",
            tooltip="Cancel line editing",
        )
        self.cancel_line_button.setProperty("iconOnly", True)
        self.remove_line_button = self._button(
            "",
            QStyle.StandardPixmap.SP_TrashIcon,
            self.remove_line_requested,
            width=36,
            object_name="dangerButton",
            tooltip="Delete the selected production line",
        )
        self.remove_line_button.setProperty("iconOnly", True)

        self.remove_selected_button = QToolButton()
        self.remove_selected_button.setText("Remove M/C")
        self.remove_selected_button.setObjectName("dangerButton")
        self.remove_selected_button.setIcon(
            self.style().standardIcon(QStyle.StandardPixmap.SP_DialogCloseButton)
        )
        self.remove_selected_button.setIconSize(QSize(14, 14))
        self.remove_selected_button.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.remove_selected_button.setFixedWidth(124)
        self.remove_selected_button.setToolTip("Remove selected machine from the layout")
        self.remove_selected_button.clicked.connect(self.remove_selected_requested.emit)

        self.export_powerpoint_button = self._button(
            "PowerPoint",
            QStyle.StandardPixmap.SP_DialogSaveButton,
            self.export_powerpoint_requested,
            width=122,
            object_name="powerPointButton",
            tooltip="Export layout to PowerPoint",
        )
        self.export_excel_button = self._button(
            "Excel",
            QStyle.StandardPixmap.SP_DialogSaveButton,
            self.export_excel_requested,
            width=88,
            object_name="excelButton",
            tooltip="Export machine list to Excel",
        )

        toolbar = QHBoxLayout()
        toolbar.setContentsMargins(0, 0, 0, 0)
        toolbar.setSpacing(8)
        toolbar.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        toolbar.addWidget(self.title)
        toolbar.addWidget(self._divider())
        toolbar.addWidget(self.line_name_input)
        toolbar.addWidget(self.update_line_button)
        toolbar.addWidget(self.edit_line_button)
        toolbar.addWidget(self.cancel_line_button)
        toolbar.addWidget(self.remove_line_button)
        toolbar.addWidget(self._divider())
        toolbar.addStretch()
        toolbar.addWidget(self.remove_selected_button)
        toolbar.addWidget(self._divider())
        toolbar.addWidget(self.export_powerpoint_button)
        toolbar.addWidget(self.export_excel_button)

        horizontal_divider = QFrame()
        horizontal_divider.setObjectName("horizontalDivider")
        horizontal_divider.setFixedHeight(1)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 11, 16, 14)
        layout.setSpacing(10)
        layout.addLayout(toolbar)
        layout.addWidget(horizontal_divider)
        layout.addWidget(layout_view, 1)

        self.set_line_state()
        self.set_layout_available(False)
        self.set_selection_available(False)
        self._set_compact(self.width() < self.COMPACT_WIDTH)

    def _button(
        self,
        text: str,
        icon: QStyle.StandardPixmap | None,
        signal: Signal,
        *,
        width: int,
        object_name: str = "",
        tooltip: str = "",
    ) -> QPushButton:
        button = QPushButton(text)
        if object_name:
            button.setObjectName(object_name)
        if icon is not None:
            button.setIcon(self.style().standardIcon(icon))
            button.setIconSize(QSize(14, 14))
        if tooltip:
            button.setToolTip(tooltip)
        button.setFixedWidth(width)
        button.clicked.connect(signal.emit)
        return button

    @staticmethod
    def _divider() -> QFrame:
        divider = QFrame()
        divider.setObjectName("verticalDivider")
        divider.setFixedSize(1, 24)
        return divider

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self._set_compact(event.size().width() < self.COMPACT_WIDTH)

    def _set_compact(self, compact: bool) -> None:
        if self._compact == compact:
            return
        self._compact = compact
        self.title.setFixedWidth(136 if compact else 144)
        self.line_name_input.setFixedWidth(128 if compact else 172)
        self._set_button(
            self.update_line_button,
            "Apply" if compact else "Apply Line",
            78 if compact else 104,
        )
        self._set_button(
            self.edit_line_button,
            "Edit" if compact else "Rename",
            58 if compact else 74,
        )
        if compact:
            self.remove_selected_button.setText("")
            self.remove_selected_button.setToolButtonStyle(Qt.ToolButtonIconOnly)
            self.remove_selected_button.setFixedWidth(36)
            self._set_button(self.export_powerpoint_button, "PPTX", 70)
            self._set_button(self.export_excel_button, "XLSX", 70)
            return
        self.remove_selected_button.setText("Remove M/C")
        self.remove_selected_button.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.remove_selected_button.setFixedWidth(124)
        self._set_button(self.export_powerpoint_button, "PowerPoint", 122)
        self._set_button(self.export_excel_button, "Excel", 88)

    @staticmethod
    def _set_button(button: QPushButton, text: str, width: int) -> None:
        button.setText(text)
        button.setFixedWidth(width)

    def line_name(self) -> str:
        return self.line_name_input.text().strip()

    def set_line_name(self, name: str) -> None:
        self.line_name_input.setText(name)

    def focus_line_name(self) -> None:
        self.line_name_input.setFocus()
        self.line_name_input.selectAll()

    def set_line_state(
        self,
        *,
        can_edit: bool = False,
        can_remove: bool = False,
        can_cancel: bool = False,
    ) -> None:
        self.edit_line_button.setEnabled(can_edit)
        self.remove_line_button.setEnabled(can_remove)
        self.cancel_line_button.setEnabled(can_cancel)

    def set_layout_available(self, available: bool) -> None:
        self.export_powerpoint_button.setEnabled(available)
        self.export_excel_button.setEnabled(available)

    def set_selection_available(self, available: bool) -> None:
        self.remove_selected_button.setEnabled(available)
