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

    def __init__(self, layout_view: LayoutView) -> None:
        super().__init__()
        self.setObjectName("workspacePanel")
        self.layout_view = layout_view
        self._compact: bool | None = None

        self.line_name_input = QLineEdit("Line 1")
        self.line_name_input.setPlaceholderText("Line name for dragged machines")
        self.line_label = QLabel("Line Name")
        self.line_label.setObjectName("fieldLabel")
        self.line_label.setFixedWidth(70)

        self.update_line_button = self._button(
            "Update Line",
            QStyle.StandardPixmap.SP_DialogApplyButton,
            self.update_line_requested,
            width=118,
            object_name="primaryButton",
        )
        self.edit_line_button = self._button(
            "Edit Line",
            None,
            self.edit_line_requested,
            width=94,
        )
        self.remove_line_button = self._button(
            "Remove Line",
            QStyle.StandardPixmap.SP_TrashIcon,
            self.remove_line_requested,
            width=118,
            object_name="dangerButton",
        )
        self.cancel_line_button = self._button(
            "Cancel Line",
            QStyle.StandardPixmap.SP_DialogCancelButton,
            self.cancel_line_requested,
            width=112,
        )

        self.remove_selected_button = QToolButton()
        self.remove_selected_button.setText("Remove Selected")
        self.remove_selected_button.setObjectName("dangerButton")
        self.remove_selected_button.setIcon(
            self.style().standardIcon(QStyle.StandardPixmap.SP_TrashIcon)
        )
        self.remove_selected_button.setIconSize(QSize(15, 15))
        self.remove_selected_button.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.remove_selected_button.setFixedWidth(144)
        self.remove_selected_button.setToolTip("Remove selected machine from layout")
        self.remove_selected_button.clicked.connect(self.remove_selected_requested.emit)

        self.export_powerpoint_button = self._button(
            "Export PowerPoint",
            QStyle.StandardPixmap.SP_DialogSaveButton,
            self.export_powerpoint_requested,
            width=154,
            object_name="powerPointButton",
            tooltip="Export layout to PowerPoint",
        )
        self.export_excel_button = self._button(
            "Export Excel",
            QStyle.StandardPixmap.SP_DialogSaveButton,
            self.export_excel_requested,
            width=122,
            object_name="excelButton",
            tooltip="Export machine list to Excel",
        )
        self.set_line_state()
        self.set_layout_available(False)
        self.set_selection_available(False)

        toolbar = QHBoxLayout()
        toolbar.setContentsMargins(0, 0, 0, 0)
        toolbar.setSpacing(8)
        title = QLabel("Production Layout")
        title.setObjectName("sectionTitle")
        toolbar.addWidget(title)
        toolbar.addWidget(self._divider())
        toolbar.addWidget(self.line_label)
        self.line_name_input.setMinimumWidth(160)
        self.line_name_input.setMaximumWidth(230)
        toolbar.addWidget(self.line_name_input, 1)
        toolbar.addWidget(self.update_line_button)
        toolbar.addWidget(self.edit_line_button)
        toolbar.addWidget(self.cancel_line_button)
        toolbar.addWidget(self._divider())
        toolbar.addWidget(self.remove_line_button)
        toolbar.addStretch()
        toolbar.addWidget(self.remove_selected_button)
        toolbar.addWidget(self._divider())
        toolbar.addWidget(self.export_powerpoint_button)
        toolbar.addWidget(self.export_excel_button)

        horizontal_divider = QFrame()
        horizontal_divider.setObjectName("horizontalDivider")
        horizontal_divider.setFixedHeight(1)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 14)
        layout.setSpacing(10)
        layout.addLayout(toolbar)
        layout.addWidget(horizontal_divider)
        layout.addWidget(layout_view, 1)
        self._set_compact(self.width() < 1420)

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
            button.setIconSize(QSize(15, 15))
        if tooltip:
            button.setToolTip(tooltip)
        button.setFixedWidth(width)
        button.clicked.connect(signal.emit)
        return button

    @staticmethod
    def _divider() -> QFrame:
        divider = QFrame()
        divider.setObjectName("verticalDivider")
        divider.setFixedSize(1, 26)
        return divider

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self._set_compact(event.size().width() < 1420)

    def _set_compact(self, compact: bool) -> None:
        if self._compact == compact:
            return
        self._compact = compact
        self.line_label.setVisible(not compact)
        if compact:
            self.line_name_input.setMinimumWidth(110)
            self.line_name_input.setMaximumWidth(150)
            self._set_button(self.update_line_button, "Apply", 78)
            self._set_button(self.edit_line_button, "Edit", 64)
            self._set_button(self.cancel_line_button, "Cancel", 76)
            self._set_button(self.remove_line_button, "Delete", 78)
            self.remove_selected_button.setText("")
            self.remove_selected_button.setToolButtonStyle(Qt.ToolButtonIconOnly)
            self.remove_selected_button.setFixedWidth(38)
            self._set_button(self.export_powerpoint_button, "PPT", 68)
            self._set_button(self.export_excel_button, "XLSX", 72)
            return
        self.line_name_input.setMinimumWidth(160)
        self.line_name_input.setMaximumWidth(230)
        self._set_button(self.update_line_button, "Update Line", 118)
        self._set_button(self.edit_line_button, "Edit Line", 94)
        self._set_button(self.cancel_line_button, "Cancel Line", 112)
        self._set_button(self.remove_line_button, "Remove Line", 118)
        self.remove_selected_button.setText("Remove Selected")
        self.remove_selected_button.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.remove_selected_button.setFixedWidth(144)
        self._set_button(self.export_powerpoint_button, "Export PowerPoint", 154)
        self._set_button(self.export_excel_button, "Export Excel", 122)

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
