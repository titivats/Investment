from __future__ import annotations

from dataclasses import asdict, dataclass, fields
from pathlib import Path

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QStackedWidget,
    QStyle,
    QTabBar,
    QVBoxLayout,
    QWidget,
)

from investment_plot.config import MACHINE_AREAS
from investment_plot.models import Machine
from investment_plot.ui.widgets import DropdownComboBox


@dataclass(frozen=True, slots=True)
class MachineFormData:
    area: str
    capex_number: str
    name: str
    model: str
    dimension: str
    budget_price: str
    machine_leadtime: str
    pr_number: str
    pr_price: str
    po_number: str
    etd: str
    eta: str
    shipment_mode: str
    latest_status: str

    @property
    def has_required_values(self) -> bool:
        return all((self.area, self.capex_number, self.name, self.model, self.dimension))

    def as_machine_kwargs(self) -> dict[str, str]:
        return asdict(self)

    def apply_to(self, machine: Machine) -> None:
        for field in fields(self):
            setattr(machine, field.name, getattr(self, field.name))


class MachineMasterPanel(QFrame):
    add_requested = Signal()
    browse_requested = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("panel")
        self.setFixedHeight(188)

        self.area_input = DropdownComboBox()
        self.area_input.addItems(MACHINE_AREAS)
        self.capex_input = QLineEdit("FY27-2125-CB-XX")
        self.capex_input.setPlaceholderText("CAPEX reference")
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Operation name")
        self.model_input = QLineEdit()
        self.model_input.setPlaceholderText("Machine description")
        self.dimension_input = QLineEdit()
        self.dimension_input.setPlaceholderText("e.g. 1200X1200MM")
        self.image_path_input = QLineEdit()
        self.image_path_input.setReadOnly(True)
        self.image_path_input.setPlaceholderText("Select JPEG/PNG image")

        self.budget_price_input = QLineEdit()
        self.budget_price_input.setPlaceholderText("Budget amount and currency")
        self.machine_leadtime_input = QLineEdit()
        self.machine_leadtime_input.setPlaceholderText("e.g. 12 weeks")
        self.pr_number_input = QLineEdit()
        self.pr_number_input.setPlaceholderText("Purchase requisition number")
        self.pr_price_input = QLineEdit()
        self.pr_price_input.setPlaceholderText("PR amount and currency")
        self.po_number_input = QLineEdit()
        self.po_number_input.setPlaceholderText("Purchase order number")
        self.latest_status_input = QLineEdit()
        self.latest_status_input.setPlaceholderText("Latest procurement status")

        self.etd_input = QLineEdit()
        self.etd_input.setPlaceholderText("YYYY-MM-DD")
        self.eta_input = QLineEdit()
        self.eta_input.setPlaceholderText("YYYY-MM-DD")
        self.shipment_mode_input = DropdownComboBox()
        self.shipment_mode_input.addItem("Select shipment mode", "")
        for mode in ("Sea", "Air", "Land", "Courier", "Hand Carry"):
            self.shipment_mode_input.addItem(mode, mode)

        self.tabs = QTabBar()
        self.tabs.setObjectName("masterTabs")
        self.tabs.setDrawBase(False)
        self.tabs.setExpanding(False)
        self.tabs.setUsesScrollButtons(False)
        for tab_name in ("Basic", "Procurement", "Logistics"):
            self.tabs.addTab(tab_name)

        self.stack = QStackedWidget()
        self.stack.setObjectName("masterStack")
        self.stack.addWidget(self._build_basic_page())
        self.stack.addWidget(
            self._build_fields_page(
                (
                    ("Budget Price", self.budget_price_input),
                    ("Machine Leadtime", self.machine_leadtime_input),
                    ("PR Number", self.pr_number_input),
                    ("PR Price", self.pr_price_input),
                    ("PO Number", self.po_number_input),
                    ("Latest Status", self.latest_status_input),
                )
            )
        )
        self.stack.addWidget(
            self._build_fields_page(
                (
                    ("ETD", self.etd_input),
                    ("ETA", self.eta_input),
                    ("Shipment Mode", self.shipment_mode_input),
                )
            )
        )
        self.tabs.currentChanged.connect(self.stack.setCurrentIndex)

        add_button = QPushButton("Add Machine")
        add_button.setObjectName("primaryButton")
        add_button.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogApplyButton))
        add_button.setIconSize(QSize(15, 15))
        add_button.setFixedWidth(154)
        add_button.setToolTip("Add this machine to the library")
        add_button.clicked.connect(self.add_requested.emit)

        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)
        header.setSpacing(0)
        title = QLabel("Machine Master Data")
        title.setObjectName("sectionTitle")
        title.setFixedWidth(156)
        header.addWidget(title)
        header.addSpacing(14)
        header.addWidget(self.tabs)
        header.addStretch()
        header.addWidget(add_button)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 10, 18, 12)
        layout.setSpacing(8)
        layout.addLayout(header)
        layout.addWidget(self.stack, 1)

    def _build_basic_page(self) -> QWidget:
        browse_button = QPushButton("Browse Image")
        browse_button.setIcon(
            self.style().standardIcon(QStyle.StandardPixmap.SP_DialogOpenButton)
        )
        browse_button.setIconSize(QSize(15, 15))
        browse_button.setFixedWidth(136)
        browse_button.setToolTip("Choose a JPEG or PNG machine image")
        browse_button.clicked.connect(self.browse_requested.emit)

        image_picker = QHBoxLayout()
        image_picker.setContentsMargins(0, 0, 0, 0)
        image_picker.setSpacing(10)
        image_picker.addWidget(self.image_path_input, 1)
        image_picker.addWidget(browse_button)

        grid = self._new_grid()
        labels = (
            "Machine Area",
            "CAPEX Number",
            "Operation",
            "Machine Description",
            "Dimension",
            "Machine Image",
        )
        for index, label_text in enumerate(labels):
            row_group, column = divmod(index, 3)
            grid.addWidget(self._field_label(label_text), row_group * 2, column)
        grid.addWidget(self.area_input, 1, 0)
        grid.addWidget(self.capex_input, 1, 1)
        grid.addWidget(self.name_input, 1, 2)
        grid.addWidget(self.model_input, 3, 0)
        grid.addWidget(self.dimension_input, 3, 1)
        grid.addLayout(image_picker, 3, 2)

        page = QWidget()
        page.setLayout(grid)
        return page

    def _build_fields_page(self, form_fields: tuple[tuple[str, QWidget], ...]) -> QWidget:
        grid = self._new_grid()
        for index, (label_text, field) in enumerate(form_fields):
            row_group, column = divmod(index, 3)
            grid.addWidget(self._field_label(label_text), row_group * 2, column)
            grid.addWidget(field, row_group * 2 + 1, column)
        if len(form_fields) <= 3:
            grid.setRowStretch(2, 1)
        page = QWidget()
        page.setLayout(grid)
        return page

    @staticmethod
    def _new_grid() -> QGridLayout:
        grid = QGridLayout()
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(4)
        grid.setAlignment(Qt.AlignmentFlag.AlignTop)
        for column in range(3):
            grid.setColumnStretch(column, 1)
        return grid

    @staticmethod
    def _field_label(text: str) -> QLabel:
        label = QLabel(text)
        label.setObjectName("fieldLabel")
        return label

    def values(self) -> MachineFormData:
        return MachineFormData(
            area=self.area_input.currentText().strip(),
            capex_number=self.capex_input.text().strip(),
            name=self.name_input.text().strip(),
            model=self.model_input.text().strip(),
            dimension=self.dimension_input.text().strip(),
            budget_price=self.budget_price_input.text().strip(),
            machine_leadtime=self.machine_leadtime_input.text().strip(),
            pr_number=self.pr_number_input.text().strip(),
            pr_price=self.pr_price_input.text().strip(),
            po_number=self.po_number_input.text().strip(),
            etd=self.etd_input.text().strip(),
            eta=self.eta_input.text().strip(),
            shipment_mode=str(self.shipment_mode_input.currentData() or "").strip(),
            latest_status=self.latest_status_input.text().strip(),
        )

    def populate(self, machine: Machine) -> None:
        self.area_input.setCurrentText(machine.area)
        self.capex_input.setText(machine.capex_number)
        self.name_input.setText(machine.name)
        self.model_input.setText(machine.model)
        self.dimension_input.setText(machine.dimension)
        self.image_path_input.setText(str(machine.image_path))
        self.budget_price_input.setText(machine.budget_price)
        self.machine_leadtime_input.setText(machine.machine_leadtime)
        self.pr_number_input.setText(machine.pr_number)
        self.pr_price_input.setText(machine.pr_price)
        self.po_number_input.setText(machine.po_number)
        self.etd_input.setText(machine.etd)
        self.eta_input.setText(machine.eta)
        shipment_index = self.shipment_mode_input.findData(machine.shipment_mode)
        if shipment_index < 0 and machine.shipment_mode:
            self.shipment_mode_input.addItem(machine.shipment_mode, machine.shipment_mode)
            shipment_index = self.shipment_mode_input.count() - 1
        self.shipment_mode_input.setCurrentIndex(max(0, shipment_index))
        self.latest_status_input.setText(machine.latest_status)
        self.tabs.setCurrentIndex(0)

    def set_image_path(self, path: Path) -> None:
        self.image_path_input.setText(str(path))

    def clear(self) -> None:
        self.capex_input.setText("FY27-2125-CB-XX")
        for line_edit in (
            self.name_input,
            self.model_input,
            self.dimension_input,
            self.image_path_input,
            self.budget_price_input,
            self.machine_leadtime_input,
            self.pr_number_input,
            self.pr_price_input,
            self.po_number_input,
            self.etd_input,
            self.eta_input,
            self.latest_status_input,
        ):
            line_edit.clear()
        self.shipment_mode_input.setCurrentIndex(0)
        self.tabs.setCurrentIndex(0)
