from PyQt6.QtWidgets import QMessageBox
from ui.styles import DIALOG_STYLE

def show_info(parent, title, message):
    msg = QMessageBox(parent)
    msg.setWindowTitle(title)
    msg.setText(message)
    msg.setIcon(QMessageBox.Icon.Information)
    msg.setStandardButtons(QMessageBox.StandardButton.Ok)
    msg.setStyleSheet(DIALOG_STYLE)
    msg.exec()

def show_error(parent, title, message):
    msg = QMessageBox(parent)
    msg.setWindowTitle(title)
    msg.setText(message)
    msg.setIcon(QMessageBox.Icon.Critical)
    msg.setStandardButtons(QMessageBox.StandardButton.Ok)
    msg.setStyleSheet(DIALOG_STYLE)
    msg.exec()

def show_confirm(parent, title, message):
    msg = QMessageBox(parent)
    msg.setWindowTitle(title)
    msg.setText(message)
    msg.setIcon(QMessageBox.Icon.Question)
    msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
    msg.button(QMessageBox.StandardButton.Yes).setText("Да")
    msg.button(QMessageBox.StandardButton.No).setText("Нет")
    msg.setStyleSheet(DIALOG_STYLE)
    return msg.exec() == QMessageBox.StandardButton.Yes