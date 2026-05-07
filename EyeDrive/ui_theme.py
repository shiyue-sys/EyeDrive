"""Shared UI theme helpers for the EyeDrive desktop app."""
from PySide2.QtCore import Qt
from PySide2.QtWidgets import QAbstractItemView, QHeaderView


BG = "#05070d"
SURFACE = "#0b1220"
SURFACE_ALT = "#0f172a"
BORDER = "#1e3a5f"
TEXT = "#e6f1ff"
MUTED = "#8aa4c4"
PRIMARY = "#00b7ff"
PRIMARY_HOVER = "#0098d8"
DANGER = "#ff4d6d"
DANGER_HOVER = "#e11d48"
SUCCESS = "#20e3b2"
SUCCESS_HOVER = "#10b981"
WARNING = "#f7b84b"
WARNING_HOVER = "#d97706"
PURPLE = "#8b5cf6"
PURPLE_HOVER = "#7c3aed"
SLATE = "#61738f"
SLATE_HOVER = "#475569"


def app_stylesheet():
    return f"""
    QWidget {{
        color: {TEXT};
        font-family: "Microsoft YaHei UI", "Segoe UI";
        font-size: 13px;
    }}
    QMainWindow, QDialog {{
        background: {BG};
    }}
    QLabel {{
        background: transparent;
    }}
    QLineEdit, QComboBox, QPlainTextEdit, QTextEdit {{
        background: {SURFACE};
        border: 1px solid {BORDER};
        border-radius: 6px;
        padding: 8px 10px;
        color: {TEXT};
        selection-background-color: #123b63;
    }}
    QLineEdit:focus, QComboBox:focus, QPlainTextEdit:focus, QTextEdit:focus {{
        border: 1px solid {PRIMARY};
        background: #0d1628;
    }}
    QComboBox::drop-down {{
        width: 24px;
        border: none;
    }}
    QComboBox QAbstractItemView {{
        background: {SURFACE};
        border: 1px solid {BORDER};
        selection-background-color: #123b63;
        selection-color: {TEXT};
        padding: 4px;
    }}
    QTabWidget::pane {{
        background: {SURFACE};
        border: 1px solid {BORDER};
        border-radius: 8px;
        top: -1px;
    }}
    QTabBar::tab {{
        background: #08111f;
        color: {MUTED};
        padding: 9px 18px;
        margin-right: 3px;
        border-top-left-radius: 6px;
        border-top-right-radius: 6px;
        border: 1px solid #14243a;
        border-bottom: none;
    }}
    QTabBar::tab:selected {{
        background: {SURFACE};
        color: {PRIMARY};
        font-weight: bold;
    }}
    QScrollBar:vertical {{
        background: transparent;
        width: 10px;
        margin: 2px;
    }}
    QScrollBar::handle:vertical {{
        background: #245078;
        border-radius: 5px;
        min-height: 32px;
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}
    QScrollBar:horizontal {{
        background: transparent;
        height: 10px;
        margin: 2px;
    }}
    QScrollBar::handle:horizontal {{
        background: #245078;
        border-radius: 5px;
        min-width: 32px;
    }}
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
        width: 0px;
    }}
    QToolTip {{
        background: #020617;
        color: white;
        border: 1px solid {BORDER};
        border-radius: 4px;
        padding: 6px 8px;
    }}
    QPushButton#primary {{
        background: {PRIMARY};
        color: white;
        border: none;
        border-radius: 6px;
        padding: 9px 16px;
        min-height: 32px;
        font-weight: bold;
    }}
    QPushButton#primary:hover {{ background: {PRIMARY_HOVER}; }}
    QPushButton#secondary {{
        background: {SURFACE};
        color: {TEXT};
        border: 1px solid {BORDER};
        border-radius: 6px;
        padding: 9px 16px;
        min-height: 32px;
        font-weight: bold;
    }}
    QPushButton#secondary:hover {{ background: #0d1b2f; }}
    QPushButton#link {{
        background: transparent;
        color: {PRIMARY};
        border: none;
        padding: 4px;
        font-weight: bold;
    }}
    QPushButton#link:hover {{
        color: {PRIMARY_HOVER};
        text-decoration: underline;
    }}
    """


def title_qss(size=22):
    return f"font-size: {size}px; font-weight: bold; color: {TEXT};"


def subtitle_qss():
    return f"color: {MUTED}; font-size: 13px;"


def card_qss(border=BORDER, background=SURFACE):
    return (
        f"background: {background}; border-radius: 8px; "
        f"border: 1px solid {border};"
    )


def button_qss(color=PRIMARY, hover=PRIMARY_HOVER, text="white"):
    return f"""
    QPushButton {{
        background: {color};
        color: {text};
        border: none;
        border-radius: 6px;
        padding: 8px 14px;
        min-height: 30px;
        font-weight: bold;
    }}
    QPushButton:hover {{ background: {hover}; }}
    QPushButton:pressed {{ padding-top: 9px; padding-bottom: 7px; }}
    QPushButton:disabled {{
        background: #182235;
        color: #5f7897;
    }}
    """


def outline_button_qss(color=PRIMARY, hover_bg="#0d1b2f"):
    return f"""
    QPushButton {{
        background: transparent;
        color: {color};
        border: 1px solid {color};
        border-radius: 6px;
        padding: 8px 14px;
        min-height: 30px;
        font-weight: bold;
    }}
    QPushButton:hover {{ background: {hover_bg}; }}
    QPushButton:disabled {{
        color: #5f7897;
        border-color: #223654;
        background: #0b1220;
    }}
    """


def link_button_qss():
    return f"""
    QPushButton {{
        background: transparent;
        color: {PRIMARY};
        border: none;
        padding: 4px;
        font-weight: bold;
    }}
    QPushButton:hover {{
        color: {PRIMARY_HOVER};
        text-decoration: underline;
    }}
    """


def mini_button_qss(color=PRIMARY, hover=PRIMARY_HOVER):
    return f"""
    QPushButton {{
        background: {color};
        color: white;
        border: none;
        border-radius: 5px;
        padding: 5px 9px;
        min-height: 24px;
        font-size: 12px;
        font-weight: bold;
    }}
    QPushButton:hover {{ background: {hover}; }}
    QPushButton:disabled {{
        background: #182235;
        color: #5f7897;
    }}
    """


def table_qss():
    return f"""
    QTableWidget {{
        background: {SURFACE};
        alternate-background-color: {SURFACE_ALT};
        border: 1px solid {BORDER};
        border-radius: 8px;
        gridline-color: transparent;
        selection-background-color: #123b63;
        selection-color: {TEXT};
    }}
    QTableWidget::item {{
        padding: 8px;
        border-bottom: 1px solid #14243a;
    }}
    QTableWidget::item:selected {{
        background: #123b63;
        color: {TEXT};
    }}
    QHeaderView::section {{
        background: #08111f;
        color: #b9d7ff;
        border: none;
        border-bottom: 1px solid {BORDER};
        padding: 9px 8px;
        font-weight: bold;
    }}
    QTableCornerButton::section {{
        background: #08111f;
        border: none;
        border-bottom: 1px solid {BORDER};
    }}
    """


def polish_table(table, row_height=44, stretch_last=True):
    table.setStyleSheet(table_qss())
    table.setAlternatingRowColors(True)
    table.setShowGrid(False)
    table.setWordWrap(False)
    table.setEditTriggers(QAbstractItemView.NoEditTriggers)
    table.setSelectionBehavior(QAbstractItemView.SelectRows)
    table.setSelectionMode(QAbstractItemView.SingleSelection)
    table.verticalHeader().setVisible(False)
    table.verticalHeader().setDefaultSectionSize(row_height)
    table.horizontalHeader().setHighlightSections(False)
    table.horizontalHeader().setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    table.horizontalHeader().setStretchLastSection(stretch_last)


def fit_table_columns(table, stretch_columns=None, fixed_columns=None):
    """Apply practical column sizing without letting long values crush actions."""
    stretch_columns = stretch_columns or []
    fixed_columns = fixed_columns or {}
    header = table.horizontalHeader()
    for col in range(table.columnCount()):
        if col in fixed_columns:
            header.setSectionResizeMode(col, QHeaderView.Fixed)
            table.setColumnWidth(col, fixed_columns[col])
        elif col in stretch_columns:
            header.setSectionResizeMode(col, QHeaderView.Stretch)
        else:
            header.setSectionResizeMode(col, QHeaderView.ResizeToContents)
