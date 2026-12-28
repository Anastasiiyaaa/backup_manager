import os
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLineEdit,
                             QPushButton, QLabel, QFileDialog, QMessageBox,
                             QTextEdit)
from PyQt6.QtCore import Qt
from business_logic.archive_engine import ArchiveEngine
from ui.styles import MAIN_BUTTON_STYLE, INPUT_STYLE
from ui.dialog_utils import show_info, show_error

class RestoreDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Восстановление")
        self.resize(500, 400)
        self.setStyleSheet("background-color: white;")
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        # Путь к архиву
        layout.addWidget(QLabel("Путь к архиву:"))
        src_layout = QHBoxLayout()
        self.archive_edit = QLineEdit()
        self.archive_edit.setStyleSheet(INPUT_STYLE)
        archive_btn = QPushButton("Обзор")
        archive_btn.clicked.connect(self.browse_archive)
        src_layout.addWidget(self.archive_edit)
        src_layout.addWidget(archive_btn)
        layout.addLayout(src_layout)

        # Пароль
        layout.addWidget(QLabel("Пароль (если есть):"))
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_edit.setStyleSheet(INPUT_STYLE)
        layout.addWidget(self.password_edit)

        # Кнопка просмотра содержимого
        preview_btn = QPushButton("Показать содержимое")
        preview_btn.setStyleSheet(MAIN_BUTTON_STYLE)
        preview_btn.clicked.connect(self.preview_archive)
        layout.addWidget(preview_btn)

        # Поле для списка файлов
        self.content_view = QTextEdit()
        self.content_view.setReadOnly(True)
        self.content_view.setStyleSheet("font-size: 12px; border: 1px solid #BDC3C7; background: #F9F9F9;")
        layout.addWidget(self.content_view)

        # Путь назначения
        layout.addWidget(QLabel("Путь назначения:"))
        dst_layout = QHBoxLayout()
        self.dest_edit = QLineEdit()
        self.dest_edit.setStyleSheet(INPUT_STYLE)
        dest_btn = QPushButton("Обзор")
        dest_btn.clicked.connect(self.browse_destination)
        dst_layout.addWidget(self.dest_edit)
        dst_layout.addWidget(dest_btn)
        layout.addLayout(dst_layout)

        # Кнопка разархивировать
        extract_btn = QPushButton("РАЗАРХИВИРОВАТЬ")
        extract_btn.setStyleSheet(MAIN_BUTTON_STYLE)
        extract_btn.clicked.connect(self.run_extract)
        layout.addWidget(extract_btn, alignment=Qt.AlignmentFlag.AlignCenter)

    def browse_archive(self):
        path, _ = QFileDialog.getOpenFileName(self, "Выберите ZIP-архив", "", "ZIP архивы (*.zip);;Все файлы (*.*)")
        if path:
            self.archive_edit.setText(path)

    def browse_destination(self):
        path = QFileDialog.getExistingDirectory(self, "Выберите папку для извлечения")
        if path:
            self.dest_edit.setText(path)

    def preview_archive(self):
        archive_path = self.archive_edit.text().strip()
        password = self.password_edit.text().strip() or None
        if not archive_path:
            show_error(self, "Ошибка", "Укажите путь к архиву")
            return
        try:
            files = ArchiveEngine.list_archive(archive_path, password)
            self.content_view.setPlainText("\n".join(files))
        except Exception as e:
            show_error(self, "Ошибка", f"Не удалось прочитать архив:\n{str(e)}")

    def run_extract(self):
        archive_path = self.archive_edit.text().strip()
        dest_path = self.dest_edit.text().strip()
        password = self.password_edit.text().strip() or None
        if not archive_path or not dest_path:
            show_error(self, "Ошибка", "Укажите путь к архиву и папку назначения")
            return
        try:
            ArchiveEngine.extract_archive(archive_path, dest_path, password)
            show_info(self, "Успех", "Разархивация прошла успешно")
            self.accept()
        except Exception as e:
            show_error(self, "Ошибка", f"Ошибка при разархивации:\n{str(e)}")