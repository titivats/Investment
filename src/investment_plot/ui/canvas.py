from __future__ import annotations

from typing import Callable

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QDragEnterEvent, QDropEvent, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QGraphicsDropShadowEffect,
    QGraphicsItem,
    QGraphicsRectItem,
    QGraphicsScene,
    QGraphicsView,
    QStyle,
    QStyleOptionGraphicsItem,
)

from investment_plot.config import (
    BASELINE_Y,
    CARD_GAP,
    CARD_HEIGHT,
    CARD_WIDTH,
    LINE_PITCH,
    LINE_TOP,
    MACHINE_MIME,
)
from investment_plot.models import LayoutMachine, Machine
from investment_plot.ui.card_renderer import build_card_pixmap


class LayoutCardItem(QGraphicsRectItem):
    def __init__(self, machine: Machine, line_name: str) -> None:
        super().__init__(0, 0, CARD_WIDTH, CARD_HEIGHT)
        self.machine = machine
        self.line_name = line_name or "Line 1"
        self.layout_row = machine.layout_row or 1
        self.layout_column = machine.layout_column or 1
        self.setFlags(
            QGraphicsItem.ItemIsMovable
            | QGraphicsItem.ItemIsSelectable
            | QGraphicsItem.ItemSendsGeometryChanges
        )
        self.setPen(QPen(Qt.NoPen))
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(12)
        shadow.setOffset(0, 3)
        self.setGraphicsEffect(shadow)
        self.card_pixmap = build_card_pixmap(
            machine,
            self.layout_row,
            self.layout_column,
            self.line_name,
        )

    def paint(
        self,
        painter: QPainter,
        option: QStyleOptionGraphicsItem | None,
        widget=None,
    ) -> None:
        painter.drawPixmap(0, 0, self.card_pixmap)
        if option and option.state & QStyle.State_Selected:
            painter.setPen(QPen(Qt.red, 4))
            painter.drawRect(2, 2, CARD_WIDTH - 4, CARD_HEIGHT - 4)

    def mouseReleaseEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        super().mouseReleaseEvent(event)
        scene = self.scene()
        if isinstance(scene, LayoutScene):
            scene.snap_and_reindex()


class LayoutScene(QGraphicsScene):
    changed_layout = Signal()
    line_selected = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self.setSceneRect(0, 0, 2400, 380)
        self._line_order: list[str] = ["Line 1"]
        self.active_line_name = "Line 1"

    def _update_scene_rect(self) -> None:
        line_count = len(self._line_order) or (1 if self.active_line_name else 0)
        height = max(220, LINE_TOP + line_count * LINE_PITCH + 20)
        self.setSceneRect(0, 0, 2400, height)

    def set_active_line_name(self, name: str) -> None:
        line_name = name.strip() or "Line 1"
        self.active_line_name = line_name
        if line_name not in self._line_order:
            self._line_order.append(line_name)
        self._update_scene_rect()
        self.update()

    def line_header_rect(self, name: str) -> QRectF | None:
        line_names = list(self._line_order)
        if self.active_line_name not in line_names:
            line_names.append(self.active_line_name)
        if name not in line_names:
            return None
        top = LINE_TOP + line_names.index(name) * LINE_PITCH
        return QRectF(12, top, 200, 40)

    def line_name_at(self, y: float, header_only: bool = False) -> str | None:
        line_names = list(self._line_order)
        if self.active_line_name not in line_names:
            line_names.append(self.active_line_name)
        for index, line_name in enumerate(line_names):
            top = LINE_TOP + index * LINE_PITCH
            bottom = top + (32 if header_only else CARD_HEIGHT + 42)
            if top <= y <= bottom:
                return line_name
        return None

    def select_line(self, name: str) -> None:
        if name in self._line_order or name == self.active_line_name:
            self.active_line_name = name
            self.line_selected.emit(name)
            self.update()

    def rename_line(self, old_name: str, new_name: str) -> None:
        new_name = new_name.strip()
        if not new_name or old_name == new_name:
            self.set_active_line_name(new_name or old_name)
            return
        if new_name in self._line_order:
            raise ValueError("Line name already exists")
        self._line_order = [new_name if name == old_name else name for name in self._line_order]
        for item in self.card_items():
            if item.line_name == old_name:
                item.line_name = new_name
        if self.active_line_name == old_name:
            self.active_line_name = new_name
        self.snap_and_reindex()

    def remove_line(self, name: str) -> None:
        for item in list(self.card_items()):
            if item.line_name == name:
                self.removeItem(item)
        self._line_order = [line for line in self._line_order if line != name]
        if self.active_line_name == name:
            self.active_line_name = self._line_order[0] if self._line_order else ""
        self._update_scene_rect()
        self.snap_and_reindex()

    def drawBackground(self, painter: QPainter, rect) -> None:  # type: ignore[no-untyped-def]
        painter.fillRect(rect, QColor("#edf2f6"))
        line_names = list(self._line_order)
        if self.active_line_name not in line_names:
            line_names.append(self.active_line_name)
        for index, line_name in enumerate(line_names):
            top = LINE_TOP + index * LINE_PITCH
            lane_rect = QRectF(12, top, 2376, CARD_HEIGHT + 42)
            painter.setBrush(QBrush(QColor("#ffffff" if index % 2 == 0 else "#f8fafc")))
            painter.setPen(QPen(QColor("#9fb8d0"), 1))
            painter.drawRoundedRect(lane_rect, 6, 6)
            label_rect = QRectF(22, top + 5, 190, 24)
            painter.setBrush(QBrush(QColor("#e4efff")))
            painter.setPen(QPen(QColor("#9bbce4"), 1))
            painter.drawRoundedRect(label_rect, 4, 4)
            painter.setPen(QPen(QColor("#123b6d"), 1))
            painter.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            painter.drawText(
                label_rect.adjusted(10, 0, -8, 0),
                Qt.AlignLeft | Qt.AlignVCenter,
                line_name,
            )
            painter.setPen(QPen(QColor("#d6e0e8"), 1, Qt.DashLine))
            painter.drawLine(24, top + 31, 2376, top + 31)

    def add_machine_card(
        self,
        machine: Machine,
        position: QPointF | None = None,
        line_name: str = "Line 1",
    ) -> LayoutCardItem:
        item = LayoutCardItem(machine, line_name)
        if position is None:
            position = QPointF(self.next_x(), BASELINE_Y)
        item.setPos(max(0, position.x()), BASELINE_Y)
        self.addItem(item)
        if item.line_name not in self._line_order:
            self._line_order.append(item.line_name)
        self.snap_and_reindex()
        return item

    def next_x(self) -> float:
        cards = self.card_items()
        if not cards:
            return 24
        return max(card.pos().x() for card in cards) + CARD_WIDTH + CARD_GAP

    def card_items(self) -> list[LayoutCardItem]:
        return [item for item in self.items() if isinstance(item, LayoutCardItem)]

    def snap_and_reindex(self) -> None:
        cards = self.card_items()
        for item in cards:
            if item.line_name not in self._line_order:
                self._line_order.append(item.line_name)
        self._update_scene_rect()
        line_order = self._line_order
        for line_index, line_name in enumerate(line_order):
            line_cards = sorted(
                (item for item in cards if item.line_name == line_name),
                key=lambda item: item.pos().x(),
            )
            target_y = BASELINE_Y + line_index * LINE_PITCH
            for column, item in enumerate(line_cards, start=1):
                target_x = 24 + (column - 1) * (CARD_WIDTH + CARD_GAP)
                item.setPos(target_x, target_y)
                item.layout_row = line_index + 1
                item.layout_column = column
                item.card_pixmap = build_card_pixmap(
                    item.machine,
                    item.layout_row,
                    item.layout_column,
                    item.line_name,
                )
                item.update()
        self.changed_layout.emit()

    def remove_selected(self) -> None:
        for item in self.selectedItems():
            if isinstance(item, LayoutCardItem):
                self.removeItem(item)
        self.snap_and_reindex()

    def refresh_machine(self, machine: Machine) -> None:
        for item in self.card_items():
            if item.machine.id != machine.id:
                continue
            item.machine = machine
            item.card_pixmap = build_card_pixmap(
                machine,
                item.layout_row,
                item.layout_column,
                item.line_name,
            )
            item.update()

    def layout_items(self) -> list[LayoutMachine]:
        cards = sorted(self.card_items(), key=lambda item: (item.pos().y(), item.pos().x()))
        return [
            LayoutMachine(
                machine=card.machine,
                x=card.pos().x(),
                y=card.pos().y(),
                row=card.layout_row,
                column=card.layout_column,
                line_name=card.line_name,
            )
            for card in cards
        ]


class LayoutView(QGraphicsView):
    def __init__(
        self,
        scene: LayoutScene,
        machines: dict[str, Machine],
        line_name_getter: Callable[[], str],
    ) -> None:
        super().__init__(scene)
        self.machines = machines
        self.line_name_getter = line_name_getter
        self.setAcceptDrops(True)
        self.setRenderHints(self.renderHints())
        self.setMinimumHeight(220)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.setObjectName("layoutView")

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        if event.mimeData().hasFormat(MACHINE_MIME):
            event.acceptProposedAction()

    def dragMoveEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        if event.mimeData().hasFormat(MACHINE_MIME):
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent) -> None:
        machine_id = bytes(event.mimeData().data(MACHINE_MIME)).decode("utf-8")
        machine = self.machines.get(machine_id)
        if not machine:
            return
        scene_pos = self.mapToScene(event.position().toPoint())
        scene = self.scene()
        if isinstance(scene, LayoutScene):
            target_line = scene.line_name_at(scene_pos.y()) or self.line_name_getter()
            scene.set_active_line_name(target_line)
            scene.add_machine_card(machine, scene_pos, target_line)
            event.acceptProposedAction()

    def mousePressEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        if event.button() == Qt.LeftButton:
            scene_pos = self.mapToScene(event.position().toPoint())
            scene = self.scene()
            if isinstance(scene, LayoutScene):
                line_name = scene.line_name_at(scene_pos.y(), header_only=True)
                if line_name:
                    scene.select_line(line_name)
        super().mousePressEvent(event)
