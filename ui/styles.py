WINDOW_STYLE = """
    QMainWindow {
        background-color: #F5F7FA;
    }
"""

MAIN_BUTTON_STYLE = """
    QPushButton {
        background-color: #AECEDE;
        color: #2C3E50;
        border: none;
        border-radius: 6px;
        font-size: 16px;
        font-weight: bold;
        padding: 8px 16px;
    }
    QPushButton:hover {
        background-color: #A0C2D9;
    }
    QPushButton:pressed {
        background-color: #92B6CE;
    }
"""

TITLE_STYLE = """
    QLabel {
        color: #2C3E50;
        font-family: 'JejuMyeongjo', Georgia, serif;
        font-size: 20px;
        letter-spacing: 10%;
        padding: 10px 0px;
        border-top: 2px solid #AECEDE;
        border-bottom: 2px solid #AECEDE;
        border-left: none;
        border-right: none;
        background: transparent;
    }
"""

INPUT_STYLE = """
    QLineEdit, QDateEdit, QTimeEdit {
        border: 1px solid #BDC3C7;
        border-radius: 4px;
        padding: 8px 12px;
        font-size: 14px;
        background: white;
        min-height: 20px;
    }
    QLineEdit:focus, QDateEdit:focus, QTimeEdit:focus {
        border-color: #1ABC9C;
    }
"""

LIST_STYLE = """
    QListWidget {
        border: 1px solid #BDC3C7;
        border-radius: 4px;
        background: white;
        outline: none;
        font-size: 14px;
    }
    QListWidget::item {
        padding: 8px;
        border: 2px solid transparent;
        border-bottom: 1px solid #ECF0F1;
        background: transparent;
        color: black;
    }
    QListWidget::item:hover {
        background-color: rgba(174, 206, 222, 0.21);
        border: 2px solid #8fa8b8;
        border-bottom: 1px solid #ECF0F1;
    }
    QListWidget::item:selected {
        background-color: #AECEDE;
        color: #2C3E50;
        border: 2px solid #8fa8b8;
        border-bottom: 1px solid #ECF0F1;
    }
"""

CHECKBOX_STYLE = """
    QCheckBox {
        font-size: 14px;
        spacing: 8px;
        background: transparent;
        border: none;
    }
    QCheckBox::indicator {
        width: 18px;
        height: 18px;
        border: 1px solid #BDC3C7;
        border-radius: 3px;
        background: white;
    }
    QCheckBox::indicator:checked {
        background-color: #AECEDE;
        border-color: #AECEDE;
    }
"""

CALENDAR_STYLE = """
    QCalendarWidget {
        background-color: white;
    }
    QCalendarWidget QWidget#qt_calendar_navigationbar {
        background-color: white;
        color: black;
    }
    QCalendarWidget QToolButton {
        color: black;
        background-color: #AECEDE;
        border: none;
        border-radius: 4px;
        padding: 4px 8px;
        font-weight: bold;
    }
    QCalendarWidget QToolButton:hover {
        background-color: #9BBFD5;
    }
    QCalendarWidget QMenu {
        background-color: white;
    }
    QCalendarWidget QSpinBox {
        border: 1px solid #BDC3C7;
        border-radius: 4px;
        padding: 2px;
    }
    QCalendarWidget QAbstractItemView:enabled {
        color: #2C3E50;
        background-color: white;
        selection-background-color: #AECEDE;
        selection-color: #2C3E50;
    }
"""

TIME_EDIT_STYLE = """
    QTimeEdit {
        min-height: 28px;
    }
    QTimeEdit::up-button {
        subcontrol-origin: border;
        subcontrol-position: top right;
        width: 20px;
        background: transparent;
        border: none;
    }
    QTimeEdit::down-button {
        subcontrol-origin: border;
        subcontrol-position: bottom right;
        width: 20px;
        background: transparent;
        border: none;
    }
    QTimeEdit::up-arrow {
        image: url(plus.svg);
        width: 12px;
        height: 12px;
    }
    QTimeEdit::down-arrow {
        image: url(minus.svg);
        width: 12px;
        height: 12px;
    }
"""

DIALOG_STYLE = """
    QMessageBox {
        background-color: white;
    }
    QMessageBox QLabel {
        color: #2C3E50;
        font-size: 14px;
        font-family: 'JejuMyeongjo', Georgia, serif;
    }
    QMessageBox QPushButton {
        background-color: #AECEDE;
        color: #2C3E50;
        border: none;
        border-radius: 6px;
        font-size: 13px;
        font-weight: bold;
        padding: 8px 16px;
        min-width: 80px;
        font-family: 'JejuMyeongjo', Georgia, serif;
    }
    QMessageBox QPushButton:hover {
        background-color: #A0C2D9;
    }
    QMessageBox QPushButton:pressed {
        background-color: #92B6CE;
    }
"""