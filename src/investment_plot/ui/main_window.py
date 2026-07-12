from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QPointF, QSize, Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSplitter,
    QStyle,
    QVBoxLayout,
    QWidget,
)

from investment_plot.config import (
    DB_PATH,
    EXCEL_EXPORT_DIR,
    IMAGE_DIR,
    LAYOUT_EXPORT_DIR,
    MACHINE_AREAS,
    PROJECT_ROOT,
)
from investment_plot.exporters import export_excel, export_powerpoint
from investment_plot.models import Machine
from investment_plot.repository import MachineRepository
from investment_plot.ui.canvas import LayoutScene, LayoutView
from investment_plot.ui.machine_list import MachineListWidget
from investment_plot.ui.master_data_panel import MachineMasterPanel
from investment_plot.ui.styles import STYLESHEET
from investment_plot.ui.widgets import DropdownComboBox
from investment_plot.ui.workspace_panel import WorkspacePanel


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Investment Plot - Mass Production Layout")
        self.resize(1600, 900)
        self.setMinimumSize(1280, 760)
        self.repository = MachineRepository(DB_PATH)
        self.machines: dict[str, Machine] = {}
        self.selected_image: Path | None = None
        self.editing_machine_id: str | None = None
        self.editing_line_name: str | None = None
        self.selected_line_name: str | None = None
        self.recipe_name_input = QLineEdit()
        self.recipe_name_input.setPlaceholderText("Recipe name for this layout")
        self.recipe_selector = DropdownComboBox()
        self.master_panel = MachineMasterPanel()
        self.master_panel.add_requested.connect(self.add_machine)
        self.master_panel.browse_requested.connect(self.browse_image)

        save_recipe_button = QPushButton("Save Recipe")
        save_recipe_button.clicked.connect(self.save_recipe)
        save_recipe_button.setObjectName("primaryButton")
        save_recipe_button.setIcon(
            self.style().standardIcon(QStyle.StandardPixmap.SP_DialogSaveButton)
        )
        save_recipe_button.setIconSize(QSize(15, 15))
        save_recipe_button.setFixedWidth(138)
        save_recipe_button.setToolTip("Save the current production layout")
        self.load_recipe_button = QPushButton("Load Recipe")
        self.load_recipe_button.clicked.connect(self.load_recipe)
        self.load_recipe_button.setIcon(
            self.style().standardIcon(QStyle.StandardPixmap.SP_DialogOpenButton)
        )
        self.load_recipe_button.setIconSize(QSize(15, 15))
        self.load_recipe_button.setFixedWidth(138)
        self.load_recipe_button.setToolTip("Load the selected saved layout")
        self.load_recipe_button.setEnabled(False)

        self.recipe_panel = QFrame()
        self.recipe_panel.setObjectName("recipePanel")
        self.recipe_panel.setFixedHeight(82)
        recipe_layout = QHBoxLayout(self.recipe_panel)
        recipe_layout.setContentsMargins(18, 9, 18, 10)
        recipe_layout.setSpacing(14)
        recipe_title = QLabel("Recipe Workflow")
        recipe_title.setObjectName("sectionTitle")
        recipe_title.setFixedWidth(156)
        recipe_layout.addWidget(recipe_title)
        recipe_divider = QFrame()
        recipe_divider.setObjectName("verticalDivider")
        recipe_divider.setFixedSize(1, 50)
        recipe_layout.addWidget(recipe_divider)

        recipe_grid = QGridLayout()
        recipe_grid.setContentsMargins(0, 0, 0, 0)
        recipe_grid.setHorizontalSpacing(12)
        recipe_grid.setVerticalSpacing(3)
        recipe_grid.setColumnStretch(0, 1)
        recipe_grid.setColumnStretch(2, 1)
        recipe_name_label = QLabel("Recipe Name")
        recipe_name_label.setObjectName("fieldLabel")
        load_recipe_label = QLabel("Saved Recipes")
        load_recipe_label.setObjectName("fieldLabel")
        recipe_grid.addWidget(recipe_name_label, 0, 0)
        recipe_grid.addWidget(load_recipe_label, 0, 2)
        recipe_grid.addWidget(self.recipe_name_input, 1, 0)
        recipe_grid.addWidget(save_recipe_button, 1, 1)
        recipe_grid.addWidget(self.recipe_selector, 1, 2)
        recipe_grid.addWidget(self.load_recipe_button, 1, 3)
        recipe_layout.addLayout(recipe_grid, 1)

        self.machine_list = MachineListWidget()
        self.machine_list.setIconSize(QSize(46, 46))
        self.machine_list.setMinimumWidth(272)
        self.machine_list.setUniformItemSizes(True)
        self.machine_list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.machine_list.setTextElideMode(Qt.ElideRight)
        self.area_filter = DropdownComboBox()
        self.area_filter.addItem("All Areas")
        self.area_filter.addItems(MACHINE_AREAS)
        self.area_filter.currentTextChanged.connect(self.refresh_machine_list)

        self.scene = LayoutScene()
        self.scene.changed_layout.connect(self.sync_layout_positions)
        self.layout_view = LayoutView(
            self.scene,
            self.machines,
            lambda: self.scene.active_line_name,
        )
        self.layout_view.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.scene.line_selected.connect(self._line_selected)

        self.edit_button = QPushButton("Edit")
        self.edit_button.setToolTip("Edit selected machine")
        self.edit_button.clicked.connect(self.edit_selected_machine)
        self.edit_button.setEnabled(False)
        self.update_button = QPushButton("Update")
        self.update_button.setToolTip("Update selected machine")
        self.update_button.clicked.connect(self.update_machine)
        self.update_button.setEnabled(False)
        self.update_button.setObjectName("primaryButton")
        self.update_button.setIcon(
            self.style().standardIcon(QStyle.StandardPixmap.SP_DialogApplyButton)
        )
        self.update_button.setIconSize(QSize(15, 15))
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setToolTip("Cancel machine edit")
        self.cancel_button.clicked.connect(self.cancel_edit)
        self.cancel_button.setEnabled(False)
        self.cancel_button.setIcon(
            self.style().standardIcon(QStyle.StandardPixmap.SP_DialogCancelButton)
        )
        self.cancel_button.setIconSize(QSize(15, 15))

        self.workspace = WorkspacePanel(self.layout_view)
        self.workspace.update_line_requested.connect(self.update_line)
        self.workspace.edit_line_requested.connect(self.edit_selected_line)
        self.workspace.remove_line_requested.connect(self.remove_selected_line)
        self.workspace.cancel_line_requested.connect(self.cancel_line_edit)
        self.workspace.remove_selected_requested.connect(self.scene.remove_selected)
        self.workspace.export_powerpoint_requested.connect(self.export_ppt)
        self.workspace.export_excel_requested.connect(self.export_xlsx)
        self.scene.selectionChanged.connect(self._layout_selection_changed)

        splitter = QSplitter()
        splitter.setObjectName("contentSplitter")
        splitter.setChildrenCollapsible(False)
        splitter.setHandleWidth(8)
        list_panel = QFrame()
        list_panel.setObjectName("sidePanel")
        list_panel.setMinimumWidth(296)
        list_panel.setMaximumWidth(360)
        list_layout = QVBoxLayout(list_panel)
        list_layout.setContentsMargins(16, 13, 16, 15)
        list_layout.setSpacing(10)
        library_header = QHBoxLayout()
        library_header.setContentsMargins(0, 0, 0, 0)
        library_title = QLabel("Machine Library")
        library_title.setObjectName("sectionTitle")
        self.machine_count_label = QLabel("0 MACHINES")
        self.machine_count_label.setObjectName("countBadge")
        library_header.addWidget(library_title)
        library_header.addStretch()
        library_header.addWidget(self.machine_count_label)
        list_layout.addLayout(library_header)
        filter_label = QLabel("Filter by Machine Area")
        filter_label.setObjectName("fieldLabel")
        list_layout.addWidget(filter_label)
        list_layout.addWidget(self.area_filter)
        machine_actions = QHBoxLayout()
        machine_actions.setSpacing(8)
        machine_actions.addWidget(self.edit_button, 1)
        machine_actions.addWidget(self.update_button, 1)
        machine_actions.addWidget(self.cancel_button, 1)
        list_layout.addLayout(machine_actions)
        list_layout.addWidget(self.machine_list)
        splitter.addWidget(list_panel)
        splitter.addWidget(self.workspace)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([320, 1180])

        root = QWidget()
        root.setObjectName("appRoot")
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(12, 12, 12, 10)
        root_layout.setSpacing(10)
        header = QFrame()
        header.setObjectName("appHeader")
        header.setFixedHeight(66)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(20, 8, 18, 8)
        title_block = QVBoxLayout()
        title_block.setSpacing(1)
        app_title = QLabel("Investment Plot")
        app_title.setObjectName("appTitle")
        app_subtitle = QLabel("Mass Production Layout Planner")
        app_subtitle.setObjectName("appSubtitle")
        title_block.addWidget(app_title)
        title_block.addWidget(app_subtitle)
        header_layout.addLayout(title_block)
        header_layout.addStretch()
        header_status = QLabel("SQLite Database  |  Local Workspace")
        header_status.setObjectName("headerStatus")
        header_layout.addWidget(header_status)
        root_layout.addWidget(header)
        root_layout.addWidget(self.recipe_panel)
        root_layout.addWidget(self.master_panel)
        root_layout.addWidget(splitter, 1)
        self.setCentralWidget(root)
        self.statusBar().showMessage("Ready")
        self.setStyleSheet(STYLESHEET)
        self.machine_list.currentItemChanged.connect(self._machine_selection_changed)
        self.load_machines()

    def _set_selected_image(self, path: Path) -> None:
        self.selected_image = path
        self.master_panel.set_image_path(path)

    def browse_image(self) -> None:
        file_name, _ = QFileDialog.getOpenFileName(
            self,
            "Select machine image",
            str(PROJECT_ROOT),
            "Images (*.jpg *.jpeg *.png)",
        )
        if file_name:
            self._set_selected_image(Path(file_name))

    def add_machine(self) -> None:
        form_data = self.master_panel.values()
        if not form_data.has_required_values or self.selected_image is None:
            QMessageBox.warning(
                self,
                "Missing data",
                "Please fill all fields and choose an image.",
            )
            return

        stored_image = self._copy_image(self.selected_image, form_data.name)
        machine = Machine.create(
            image_path=stored_image,
            **form_data.as_machine_kwargs(),
        )
        self.repository.add_machine(machine)
        self.machines[machine.id] = machine
        self.refresh_machine_list()
        self._clear_form()
        self.statusBar().showMessage(f"Added {machine.name} to Machine List")

    def _machine_selection_changed(
        self,
        current,
        previous,
    ) -> None:  # type: ignore[no-untyped-def]
        self.edit_button.setEnabled(current is not None and self.editing_machine_id is None)

    def _layout_selection_changed(self) -> None:
        self.workspace.set_selection_available(bool(self.scene.selectedItems()))

    def _line_selected(self, name: str) -> None:
        self.selected_line_name = name
        self.editing_line_name = None
        self.workspace.set_line_name(name)
        self.workspace.set_line_state(can_edit=True, can_remove=True)
        self.statusBar().showMessage(f"Selected {name}")

    def edit_selected_line(self) -> None:
        if self.selected_line_name:
            self.editing_line_name = self.selected_line_name
            self.workspace.set_line_state(can_edit=True, can_remove=True, can_cancel=True)
            self.workspace.focus_line_name()

    def update_line(self) -> None:
        name = self.workspace.line_name()
        if not name:
            QMessageBox.warning(self, "Line name required", "Enter a line name first.")
            return
        try:
            if self.editing_line_name and self.editing_line_name != name:
                self.scene.rename_line(self.editing_line_name, name)
            else:
                self.scene.set_active_line_name(name)
        except ValueError as error:
            QMessageBox.warning(self, "Duplicate line name", str(error))
            return
        self.selected_line_name = name
        self.editing_line_name = None
        self.scene.set_selected_line(name)
        self.workspace.set_line_state(can_edit=True, can_remove=True)
        line_header = self.scene.line_header_rect(name)
        if line_header is not None:
            self.layout_view.ensureVisible(line_header, 16, 16)
        self.statusBar().showMessage(f"Line ready: {name}")

    def remove_selected_line(self) -> None:
        name = self.selected_line_name or self.scene.active_line_name
        answer = QMessageBox.question(
            self,
            "Remove line",
            f"Remove {name} and all machines placed on this line?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        self.scene.remove_line(name)
        self.selected_line_name = None
        self.editing_line_name = None
        self.workspace.set_line_name(self.scene.active_line_name)
        self.workspace.set_line_state()

    def cancel_line_edit(self) -> None:
        self.editing_line_name = None
        self.selected_line_name = None
        self.scene.set_selected_line(None)
        self.workspace.set_line_name(self.scene.active_line_name)
        self.workspace.set_line_state()

    def edit_selected_machine(self) -> None:
        item = self.machine_list.currentItem()
        if item is None:
            return
        machine_id = item.data(Qt.UserRole)
        machine = self.machines.get(machine_id)
        if machine is None:
            return
        self.editing_machine_id = machine.id
        self.master_panel.populate(machine)
        self._set_selected_image(machine.image_path)
        self.edit_button.setEnabled(False)
        self.update_button.setEnabled(True)
        self.cancel_button.setEnabled(True)
        self.statusBar().showMessage(f"Editing {machine.name}")

    def update_machine(self) -> None:
        if self.editing_machine_id is None:
            return
        machine = self.machines.get(self.editing_machine_id)
        if machine is None:
            self.cancel_edit()
            return
        form_data = self.master_panel.values()
        if not form_data.has_required_values:
            QMessageBox.warning(self, "Missing data", "Please fill all fields.")
            return

        image_path = machine.image_path
        if self.selected_image and self.selected_image != machine.image_path:
            image_path = self._copy_image(self.selected_image, form_data.name)
        form_data.apply_to(machine)
        machine.image_path = image_path
        self.repository.update_machine(machine)
        self._refresh_machine_cards(machine)
        self.refresh_machine_list()
        self.cancel_edit()
        self.statusBar().showMessage(f"Updated {machine.name}")

    def cancel_edit(self) -> None:
        self.editing_machine_id = None
        self._clear_form()
        self.update_button.setEnabled(False)
        self.cancel_button.setEnabled(False)
        self.edit_button.setEnabled(self.machine_list.currentItem() is not None)

    def _refresh_machine_cards(self, machine: Machine) -> None:
        self.scene.refresh_machine(machine)

    def load_machines(self) -> None:
        self.machines = {machine.id: machine for machine in self.repository.list_machines()}
        self.layout_view.machines = self.machines
        self.refresh_machine_list()
        self.refresh_recipe_list()

    def refresh_recipe_list(self) -> None:
        current = self.recipe_selector.currentText()
        self.recipe_selector.blockSignals(True)
        self.recipe_selector.clear()
        self.recipe_selector.addItems(self.repository.list_recipes())
        if current:
            self.recipe_selector.setCurrentText(current)
        self.recipe_selector.blockSignals(False)
        self.load_recipe_button.setEnabled(self.recipe_selector.count() > 0)

    def save_recipe(self) -> None:
        name = self.recipe_name_input.text().strip()
        items = self.scene.layout_items()
        if not name:
            QMessageBox.warning(self, "Recipe name required", "Enter a recipe name first.")
            return
        if not items:
            QMessageBox.warning(
                self,
                "Empty layout",
                "Drag machines into the layout area before saving.",
            )
            return
        self.repository.save_recipe(name, items)
        self.repository.sync_layout_positions(items)
        self.refresh_recipe_list()
        self.recipe_selector.setCurrentText(name)
        self.setWindowTitle(f"Investment Plot - {name}")
        self.statusBar().showMessage(f"Recipe saved: {name}")

    def load_recipe(self) -> None:
        name = self.recipe_selector.currentText().strip()
        if not name:
            return
        items = self.repository.load_recipe(name, self.machines)
        self.scene.clear()
        self.scene._line_order.clear()
        for item in items:
            self.scene.add_machine_card(item.machine, QPointF(item.x, item.y), item.line_name)
        self.recipe_name_input.setText(name)
        active_line = items[0].line_name if items else "Line 1"
        self.workspace.set_line_name(active_line)
        self.scene.set_active_line_name(active_line)
        self.selected_line_name = active_line if items else None
        self.scene.set_selected_line(active_line if items else None)
        self.editing_line_name = None
        self.workspace.set_line_state(can_edit=bool(items), can_remove=bool(items))
        self.setWindowTitle(f"Investment Plot - {name}")
        self.statusBar().showMessage(f"Recipe loaded: {name}")

    def sync_layout_positions(self) -> None:
        items = self.scene.layout_items()
        self.repository.sync_layout_positions(items)
        has_layout = bool(items)
        self.workspace.set_layout_available(has_layout)
        for item in items:
            item.machine.layout_row = item.row
            item.machine.layout_column = item.column
        if self.editing_machine_id is None:
            self.refresh_machine_list()

    def refresh_machine_list(self) -> None:
        if not hasattr(self, "machine_list"):
            return
        selected_area = (
            self.area_filter.currentText() if hasattr(self, "area_filter") else "All Areas"
        )
        self.machine_list.clear()
        for machine in self.machines.values():
            if selected_area != "All Areas" and machine.area != selected_area:
                continue
            self._add_machine_to_list(machine)
        if hasattr(self, "machine_count_label"):
            count = self.machine_list.count()
            suffix = "MACHINE" if count == 1 else "MACHINES"
            self.machine_count_label.setText(f"{count} {suffix}")

    def _add_machine_to_list(self, machine: Machine) -> None:
        label = f"[{machine.area}] {machine.name}\n{machine.model} | {machine.dimension}"
        item = QListWidgetItem(label)
        item.setToolTip(label)
        item.setData(Qt.UserRole, machine.id)
        thumb = QPixmap(str(machine.image_path))
        if not thumb.isNull():
            item.setIcon(thumb.scaled(64, 64, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        self.machine_list.addItem(item)

    def _copy_image(self, path: Path, name: str) -> Path:
        IMAGE_DIR.mkdir(parents=True, exist_ok=True)
        suffix = path.suffix.lower() if path.suffix else ".jpg"
        safe_name = "".join(char if char.isalnum() or char in ("-", "_") else "_" for char in name)
        target = IMAGE_DIR / f"{safe_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}{suffix}"
        shutil.copy2(path, target)
        return target

    def _clear_form(self) -> None:
        self.master_panel.clear()
        self.selected_image = None

    def export_ppt(self) -> None:
        items = self.scene.layout_items()
        if not items:
            QMessageBox.warning(
                self,
                "Empty layout",
                "Drag machines into the layout area before exporting.",
            )
            return
        self.repository.sync_layout_positions(items)
        recipe_prefix = _safe_filename(self.recipe_name_input.text().strip())
        prefix = f"{recipe_prefix}_" if recipe_prefix else ""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = LAYOUT_EXPORT_DIR / f"{prefix}machine_layout_{timestamp}.pptx"
        export_powerpoint(items, path, self.recipe_name_input.text().strip())
        self.statusBar().showMessage(f"PowerPoint exported: {path}")
        QMessageBox.information(self, "Export complete", f"Saved PowerPoint:\n{path}")

    def export_xlsx(self) -> None:
        items = self.scene.layout_items()
        if not items:
            QMessageBox.warning(
                self,
                "Empty layout",
                "Drag machines into the layout area before exporting.",
            )
            return
        self.repository.sync_layout_positions(items)
        recipe_prefix = _safe_filename(self.recipe_name_input.text().strip())
        prefix = f"{recipe_prefix}_" if recipe_prefix else ""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = EXCEL_EXPORT_DIR / f"{prefix}machine_list_{timestamp}.xlsx"
        export_excel(items, path, self.recipe_name_input.text().strip())
        self.statusBar().showMessage(f"Excel exported: {path}")
        QMessageBox.information(self, "Export complete", f"Saved Excel:\n{path}")


def _safe_filename(value: str) -> str:
    return "".join(char if char.isalnum() or char in ("-", "_") else "_" for char in value)
