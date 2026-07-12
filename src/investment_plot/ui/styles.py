from __future__ import annotations

STYLESHEET = """
QMainWindow, QWidget#appRoot {
    background: #edf1f5;
}
QWidget {
    color: #1d3348;
    font-family: "Segoe UI";
    font-size: 13px;
}
QFrame#appHeader {
    background: #173f70;
    border: 1px solid #12365f;
    border-radius: 6px;
}
QLabel#appTitle {
    color: #ffffff;
    font-size: 20px;
    font-weight: 700;
    letter-spacing: 0px;
}
QLabel#appSubtitle {
    color: #c9d9eb;
    font-size: 12px;
    letter-spacing: 0px;
}
QLabel#headerStatus {
    color: #e7f0fa;
    background: #214c7e;
    border: 1px solid #527aa5;
    border-radius: 4px;
    padding: 7px 12px;
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 0px;
}
QLabel#sectionTitle {
    color: #173f70;
    font-size: 15px;
    font-weight: 700;
    padding: 1px 0;
    letter-spacing: 0px;
}
QLabel#fieldLabel {
    color: #54687a;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0px;
}
QTabBar#masterTabs {
    background: transparent;
}
QTabBar#masterTabs::tab {
    min-width: 82px;
    min-height: 28px;
    padding: 0 10px;
    margin: 0 2px;
    color: #66798b;
    background: transparent;
    border: none;
    border-bottom: 2px solid transparent;
    font-size: 12px;
    font-weight: 600;
}
QTabBar#masterTabs::tab:hover {
    color: #2458c6;
    background: #f3f7fc;
}
QTabBar#masterTabs::tab:selected {
    color: #173f70;
    border-bottom-color: #2458c6;
}
QStackedWidget#masterStack {
    background: transparent;
    border: none;
}
QLabel#countBadge {
    color: #246247;
    background: #e7f5ed;
    border: 1px solid #c7e6d4;
    border-radius: 4px;
    padding: 3px 7px;
    font-size: 9px;
    font-weight: 700;
    letter-spacing: 0px;
}
QFrame#panel, QFrame#sidePanel, QFrame#workspacePanel {
    background: #ffffff;
    border: 1px solid #d5dde6;
    border-radius: 6px;
}
QFrame#verticalDivider, QFrame#horizontalDivider {
    background: #e0e6ed;
    border: none;
}
QListWidget#machineList {
    background: #fbfcfd;
    border: 1px solid #d5dde6;
    border-radius: 5px;
    padding: 4px;
    outline: none;
}
QListWidget#machineList::item {
    min-height: 52px;
    padding: 7px 9px;
    margin: 2px 0;
    border: 1px solid transparent;
    border-radius: 4px;
    color: #1d3348;
}
QListWidget#machineList::item:hover {
    background: #f0f5fb;
    border-color: #d9e5f1;
}
QListWidget#machineList::item:selected {
    background: #e1edfb;
    color: #173f70;
    border-color: #a9c4e2;
}
QGraphicsView#layoutView {
    background: #eef2f5;
    border: 1px solid #cbd5df;
    border-radius: 5px;
}
QSplitter#contentSplitter::handle {
    background: transparent;
}
QLineEdit, QComboBox {
    min-height: 32px;
    max-height: 32px;
    border: 1px solid #b8c5d2;
    border-radius: 4px;
    padding: 0 10px;
    background: #ffffff;
    selection-background-color: #2b63c6;
}
QLineEdit[readOnly="true"] {
    color: #5d6f80;
    background: #f7f9fb;
}
QLineEdit:focus, QComboBox:focus {
    border: 1px solid #2b63c6;
    background: #ffffff;
}
QLineEdit:disabled, QComboBox:disabled {
    color: #98a3ad;
    background: #f3f5f7;
    border-color: #d8dee5;
}
QComboBox::drop-down {
    width: 28px;
    border: none;
}
QComboBox QAbstractItemView {
    background: #ffffff;
    border: 1px solid #b8c5d2;
    selection-background-color: #e1edfb;
    selection-color: #173f70;
    outline: none;
}
QPushButton, QToolButton {
    min-height: 32px;
    max-height: 32px;
    border: 1px solid #9bafc1;
    border-radius: 4px;
    padding: 0 12px;
    color: #26435e;
    background: #ffffff;
    font-weight: 600;
    letter-spacing: 0px;
}
QPushButton:hover, QToolButton:hover {
    color: #173f70;
    background: #edf4fc;
    border-color: #6f93b6;
}
QPushButton:pressed, QToolButton:pressed {
    background: #dfeaf6;
}
QPushButton:disabled, QToolButton:disabled {
    color: #9ba5ae;
    background: #f3f5f7;
    border-color: #d8dee5;
}
QPushButton#primaryButton {
    color: #ffffff;
    background: #2458c6;
    border-color: #2458c6;
}
QPushButton#primaryButton:hover {
    color: #ffffff;
    background: #1d49a7;
    border-color: #1d49a7;
}
QPushButton#primaryButton:pressed {
    background: #173d8c;
}
QPushButton#primaryButton:disabled {
    color: #aab5c2;
    background: #e8ecf1;
    border-color: #d7dee6;
}
QPushButton#dangerButton, QToolButton#dangerButton {
    color: #a33a35;
    background: #fff8f7;
    border-color: #e3b5b1;
}
QPushButton#dangerButton:hover, QToolButton#dangerButton:hover {
    color: #8f2f2a;
    background: #ffefed;
    border-color: #d99690;
}
QPushButton#dangerButton:disabled, QToolButton#dangerButton:disabled {
    color: #aaa3a2;
    background: #f5f3f3;
    border-color: #ddd9d9;
}
QPushButton#powerPointButton {
    color: #8a4a1c;
    background: #fff9f3;
    border-color: #dfb589;
}
QPushButton#powerPointButton:hover {
    background: #ffeddc;
    border-color: #c99158;
}
QPushButton#excelButton {
    color: #216442;
    background: #f4fbf7;
    border-color: #9bc8ad;
}
QPushButton#excelButton:hover {
    background: #e6f5ec;
    border-color: #76ae8d;
}
QPushButton#powerPointButton:disabled, QPushButton#excelButton:disabled {
    color: #9ba5ae;
    background: #f3f5f7;
    border-color: #d8dee5;
}
QScrollBar:vertical {
    background: #eef2f5;
    width: 11px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: #aab8c5;
    min-height: 28px;
    border-radius: 4px;
    margin: 2px;
}
QScrollBar:horizontal {
    background: #eef2f5;
    height: 11px;
    margin: 0;
}
QScrollBar::handle:horizontal {
    background: #aab8c5;
    min-width: 28px;
    border-radius: 4px;
    margin: 2px;
}
QScrollBar::add-line, QScrollBar::sub-line {
    width: 0;
    height: 0;
}
QScrollBar::add-page, QScrollBar::sub-page {
    background: transparent;
}
QStatusBar {
    color: #526779;
    background: #e9eef3;
    border-top: 1px solid #d5dde6;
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
