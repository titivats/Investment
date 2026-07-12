from __future__ import annotations

from PySide6.QtCore import QByteArray, QMimeData, Qt
from PySide6.QtWidgets import QListWidget, QListWidgetItem

from investment_plot.config import MACHINE_MIME


class MachineListWidget(QListWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setDragEnabled(True)
        self.setSelectionMode(QListWidget.SingleSelection)
        self.setObjectName("machineList")

    def mimeTypes(self) -> list[str]:
        return [MACHINE_MIME]

    def mimeData(self, items: list[QListWidgetItem]) -> QMimeData:
        data = QMimeData()
        if items:
            data.setData(MACHINE_MIME, QByteArray(items[0].data(Qt.UserRole).encode("utf-8")))
        return data
