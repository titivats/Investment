from __future__ import annotations

STYLESHEET = """
QMainWindow, QWidget#appRoot {
    background: #eef2f6;
}
QWidget {
    color: #20384f;
    font-family: "Segoe UI";
    font-size: 13px;
    letter-spacing: 0px;
}
QFrame#appHeader {
    background: #163f70;
    border: 1px solid #12375f;
    border-radius: 6px;
}
QLabel#appTitle {
    color: #ffffff;
    font-size: 21px;
    font-weight: 700;
}
QLabel#appSubtitle {
    color: #cbd9e8;
    font-size: 12px;
}
QLabel#headerStatus {
    color: #eaf2fa;
    background: #214c7d;
    border: 1px solid #4d76a0;
    border-radius: 4px;
    padding: 6px 11px;
    font-size: 10px;
    font-weight: 600;
}
QLabel#sectionTitle {
    color: #153d6b;
    font-size: 15px;
    font-weight: 700;
    padding: 0;
}
QLabel#fieldLabel {
    color: #536a7e;
    font-size: 12px;
    font-weight: 600;
}
QLabel#countBadge {
    color: #216345;
    background: #e8f5ed;
    border: 1px solid #c5e2d1;
    border-radius: 4px;
    padding: 3px 8px;
    font-size: 9px;
    font-weight: 700;
}
QFrame#panel, QFrame#recipePanel, QFrame#sidePanel, QFrame#workspacePanel {
    background: #ffffff;
    border: 1px solid #d3dde6;
    border-radius: 6px;
}
QFrame#verticalDivider, QFrame#horizontalDivider {
    background: #dfe6ed;
    border: none;
}
QTabBar#masterTabs {
    background: transparent;
}
QTabBar#masterTabs::tab {
    min-width: 88px;
    min-height: 30px;
    padding: 0 12px;
    margin: 0 1px;
    color: #607588;
    background: transparent;
    border: none;
    border-bottom: 2px solid transparent;
    font-size: 12px;
    font-weight: 600;
}
QTabBar#masterTabs::tab:hover {
    color: #2459ad;
    background: #f3f7fb;
}
QTabBar#masterTabs::tab:selected {
    color: #153d6b;
    border-bottom-color: #2b63c7;
}
QStackedWidget#masterStack {
    background: transparent;
    border: none;
}
QListWidget#machineList {
    background: #fbfcfd;
    border: 1px solid #d3dde6;
    border-radius: 5px;
    padding: 4px;
    outline: none;
}
QListWidget#machineList::item {
    min-height: 56px;
    padding: 7px 9px;
    margin: 2px 0;
    border: 1px solid transparent;
    border-radius: 4px;
    color: #20384f;
}
QListWidget#machineList::item:hover {
    background: #f0f5fa;
    border-color: #d7e3ee;
}
QListWidget#machineList::item:selected {
    color: #153d6b;
    background: #e4eef9;
    border-color: #a9c2dc;
}
QGraphicsView#layoutView {
    background: #eef3f7;
    border: 1px solid #c8d4df;
    border-radius: 5px;
}
QSplitter#contentSplitter::handle {
    background: transparent;
}
QLineEdit, QComboBox {
    min-height: 34px;
    max-height: 34px;
    selection-background-color: #2b63c7;
    selection-color: #ffffff;
}
QLineEdit {
    color: #20384f;
    background: #ffffff;
    border: 1px solid #afbecc;
    border-radius: 5px;
    padding: 0 11px;
}
QLineEdit:hover {
    border-color: #8fa5ba;
}
QLineEdit:focus {
    background: #ffffff;
    border: 1px solid #2f69c9;
}
QLineEdit[readOnly="true"] {
    color: #657789;
    background: #f7f9fb;
}
QLineEdit:disabled {
    color: #98a3ad;
    background: #f2f5f7;
    border-color: #d5dde5;
}
QComboBox {
    min-height: 36px;
    max-height: 36px;
    border: none;
    padding: 0;
    background: transparent;
}
QComboBox QAbstractItemView {
    color: #20384f;
    background: #ffffff;
    border: 1px solid #afbecc;
    border-radius: 4px;
    padding: 3px;
    selection-background-color: #e4eef9;
    selection-color: #153d6b;
    outline: none;
}
QComboBox QAbstractItemView::item {
    min-height: 28px;
    padding: 3px 8px;
}
QPushButton, QToolButton {
    min-height: 34px;
    max-height: 34px;
    color: #29465f;
    background: #ffffff;
    border: 1px solid #9eafbf;
    border-radius: 5px;
    padding: 0 12px;
    font-weight: 600;
}
QPushButton:hover, QToolButton:hover {
    color: #153d6b;
    background: #eef4fa;
    border-color: #6f91b2;
}
QPushButton:pressed, QToolButton:pressed {
    background: #dfeaf5;
    border-color: #567da3;
}
QPushButton:focus, QToolButton:focus {
    border-color: #2f69c9;
}
QPushButton:disabled, QToolButton:disabled {
    color: #99a5af;
    background: #f2f4f6;
    border-color: #d5dde5;
}
QPushButton#iconButton, QToolButton#iconButton, QPushButton[iconOnly="true"] {
    min-width: 36px;
    max-width: 36px;
    padding: 0;
}
QPushButton#primaryButton, QToolButton#primaryButton {
    color: #ffffff;
    background: #285fc5;
    border-color: #285fc5;
}
QPushButton#primaryButton:hover, QToolButton#primaryButton:hover {
    color: #ffffff;
    background: #204fa8;
    border-color: #204fa8;
}
QPushButton#primaryButton:pressed, QToolButton#primaryButton:pressed {
    background: #19428f;
    border-color: #19428f;
}
QPushButton#primaryButton:disabled, QToolButton#primaryButton:disabled {
    color: #a7b3c0;
    background: #e7ebf0;
    border-color: #d4dce4;
}
QPushButton#dangerButton, QToolButton#dangerButton {
    color: #a13c36;
    background: #fff9f8;
    border-color: #dfb5b1;
}
QPushButton#dangerButton:hover, QToolButton#dangerButton:hover {
    color: #8f302b;
    background: #ffefed;
    border-color: #d18e87;
}
QPushButton#dangerButton:disabled, QToolButton#dangerButton:disabled {
    color: #aaa4a3;
    background: #f5f3f3;
    border-color: #ddd9d9;
}
QPushButton#powerPointButton {
    color: #86501f;
    background: #fff9f3;
    border-color: #d8b58f;
}
QPushButton#powerPointButton:hover {
    color: #754216;
    background: #ffeddc;
    border-color: #c99057;
}
QPushButton#excelButton {
    color: #226143;
    background: #f4faf6;
    border-color: #9fc6ae;
}
QPushButton#excelButton:hover {
    color: #174f35;
    background: #e5f4eb;
    border-color: #75aa89;
}
QPushButton#powerPointButton:disabled, QPushButton#excelButton:disabled {
    color: #99a5af;
    background: #f2f4f6;
    border-color: #d5dde5;
}
QScrollBar:vertical {
    width: 10px;
    margin: 0;
    background: #eef2f5;
}
QScrollBar::handle:vertical {
    min-height: 30px;
    margin: 2px;
    background: #a8b7c4;
    border-radius: 3px;
}
QScrollBar::handle:vertical:hover {
    background: #879cad;
}
QScrollBar:horizontal {
    height: 10px;
    margin: 0;
    background: #eef2f5;
}
QScrollBar::handle:horizontal {
    min-width: 30px;
    margin: 2px;
    background: #a8b7c4;
    border-radius: 3px;
}
QScrollBar::handle:horizontal:hover {
    background: #879cad;
}
QScrollBar::add-line, QScrollBar::sub-line {
    width: 0;
    height: 0;
}
QScrollBar::add-page, QScrollBar::sub-page {
    background: transparent;
}
QStatusBar {
    min-height: 20px;
    max-height: 20px;
    color: #566b7e;
    background: #e9eef3;
    border-top: 1px solid #d3dde6;
    font-size: 11px;
}
QStatusBar::item {
    border: none;
}
QToolTip {
    color: #ffffff;
    background: #24384b;
    border: 1px solid #24384b;
    padding: 5px 7px;
}
"""
