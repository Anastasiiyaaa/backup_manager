from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import Qt
from ui.styles import MAIN_BUTTON_STYLE

class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("О программе")
        self.resize(400, 250)
        self.setStyleSheet("background-color: white;")
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(10)

        title = QLabel("Менеджер архивации файлов")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2C3E50;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        info = QLabel(
            "Версия 1.0\n\n"
            "Разработано в рамках выпускной\n"
            "квалификационной работы.\n\n"
            "© 2026 Арефьева Анастасия Юрьевна"
        )
        info.setStyleSheet("font-size: 14px; color: #34495E;")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(info)

        close_btn = QPushButton("Закрыть")
        close_btn.setStyleSheet(MAIN_BUTTON_STYLE)
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignCenter)