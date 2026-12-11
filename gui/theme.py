"""The dark forge color system and Qt interaction states."""

from PySide6.QtGui import QColor, QFont

INK = "#111013"
PANEL = "#1b191d"
PANEL_LIGHT = "#252024"
LINE = "#3e3234"
TEXT = "#f5e8d5"
MUTED = "#b7a697"
EMBER = "#f3a05b"
GOLD = "#edc278"
MINT = "#9dbf98"
ERROR = "#f29489"
RARITY = {
    "Common": "#c9bdae", "Uncommon": "#a9cc8d", "Rare": "#84bce4",
    "Epic": "#cfa0ed", "Legendary": "#ffd28c",
}


def font(size, bold=False, display=False):
    result = QFont("Georgia" if display else "Segoe UI")
    result.setPixelSize(size)
    result.setBold(bold)
    return result


def rarity_color(item):
    return QColor(RARITY.get(item.rarity, TEXT))


STYLES = f"""
QWidget {{ color: {TEXT}; font-family: 'Segoe UI'; font-size: 13px; }}
QMainWindow, QWidget#shell {{ background: {INK}; }}
QFrame#rail {{ background: #171519; border-right: 1px solid {LINE}; }}
QFrame#header {{ background: #171519; border-bottom: 1px solid {LINE}; }}
QFrame#card {{ border: 1px solid {LINE}; border-radius: 12px; background: {PANEL}; }}
QFrame#status {{ border: 1px solid {LINE}; border-radius: 8px; background: #241e21; }}
QLabel {{ background: transparent; }}
QLabel[role="heading"] {{ font-family: Georgia; font-size: 30px; color: {TEXT}; }}
QLabel[role="title"] {{ font-family: Georgia; font-size: 21px; color: {TEXT}; }}
QLabel[role="big"] {{ font-family: Georgia; font-size: 24px; color: {GOLD}; }}
QLabel[role="muted"] {{ color: {MUTED}; }}
QLabel[role="accent"] {{ color: {EMBER}; font-weight: 600; }}
QLabel[role="good"] {{ color: {MINT}; }}
QLabel[role="error"] {{ color: {ERROR}; }}
QLabel[role="micro"] {{ color: {MUTED}; font-size: 11px; }}
QPushButton, QToolButton {{
    background: #2a2326; color: {TEXT}; border: 1px solid #493a39; border-radius: 7px;
    padding: 7px 12px; min-height: 20px;
}}
QPushButton:hover, QToolButton:hover {{ background: #3a2c2a; border-color: #916149; }}
QPushButton:pressed, QToolButton:pressed {{ background: #4f322c; }}
QPushButton:focus, QToolButton:focus {{ border-color: {EMBER}; }}
QPushButton:disabled, QToolButton:disabled {{ color: #82746d; background: #211d20; border-color: #342c2e; }}
QPushButton[primary="true"] {{ background: #a84b2f; border-color: #d27b50; color: #fff0dd; font-weight: 600; }}
QPushButton[primary="true"]:hover {{ background: #bf5e3c; border-color: {EMBER}; }}
QPushButton[primary="true"]:pressed {{ background: #8c3d28; }}
QPushButton[primary="true"]:disabled {{ background: #332324; border-color: #593a35; color: #98817b; }}
QPushButton[nav="true"] {{
    text-align: left; background: transparent; border-color: transparent; padding: 7px 12px; color: #c5b3a5;
}}
QPushButton[nav="true"]:hover {{ background: #272025; color: {TEXT}; }}
QPushButton[nav="true"]:checked {{ background: #3b2827; color: #ffd1a1; border-color: #6d4540; }}
QLineEdit, QComboBox, QSpinBox {{
    color: {TEXT}; background: #151316; border: 1px solid #473738; border-radius: 7px;
    padding: 6px 9px; min-height: 20px; selection-background-color: #774536;
}}
QLineEdit:hover, QComboBox:hover, QSpinBox:hover {{ border-color: #896548; }}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus {{ border-color: {EMBER}; }}
QComboBox:disabled, QSpinBox:disabled {{ color: #85736b; }}
QComboBox QAbstractItemView {{ background: #201b20; selection-background-color: #56392f; border: 1px solid #735043; }}
QListWidget {{ background: #151316; border: 1px solid {LINE}; border-radius: 8px; outline: 0; padding: 4px; }}
QListWidget::item {{ min-height: 30px; padding: 3px 6px; border-bottom: 1px solid #30272b; }}
QListWidget::item:hover {{ background: #2e2527; }}
QListWidget::item:selected {{ background: #4b322d; color: #ffe0ad; }}
QScrollArea {{ background: transparent; border: 0; }}
QScrollBar:vertical {{ background: #1b181b; width: 9px; margin: 0; }}
QScrollBar::handle:vertical {{ background: #6f5147; min-height: 25px; border-radius: 4px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QProgressBar {{ background: #32262a; border: 0; border-radius: 3px; min-height: 6px; max-height: 6px; }}
QProgressBar::chunk {{ background: {EMBER}; border-radius: 3px; }}
QCheckBox {{ color: {MUTED}; spacing: 7px; }}
QCheckBox:hover {{ color: {TEXT}; }}
QToolTip {{ background: #282127; color: {TEXT}; border: 1px solid #8b604a; padding: 6px; }}
QMessageBox, QDialog {{ background: #201b20; }}
QGraphicsView {{ border: 1px solid {LINE}; border-radius: 8px; background: #141216; }}
"""
