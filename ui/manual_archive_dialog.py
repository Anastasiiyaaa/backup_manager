import os
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLineEdit,
                             QPushButton, QLabel, QFileDialog, QMessageBox)
from PyQt6.QtCore import Qt
from business_logic.archive_engine import ArchiveEngine
from ui.progress_dialog import ProgressDialog, ArchiveWorker
from ui.styles import MAIN_BUTTON_STYLE, INPUT_STYLE
from ui.dialog_utils import show_info, show_error, show_confirm

class ManualArchiveDialog(QDialog):
    def __init__(self, parent=None, history_logger=None):
        super().__init__(parent)
        self.history_logger = history_logger
        self.setWindowTitle("Ручная архивация")
        self.resize(450, 300)
        self.setStyleSheet("background-color: white;")
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        layout.addWidget(QLabel("Папка для архивации:"))
        src_layout = QHBoxLayout()
        self.source_edit = QLineEdit()
        self.source_edit.setStyleSheet(INPUT_STYLE)
        src_btn = QPushButton("Обзор")
        src_btn.clicked.connect(self.browse_source)
        src_layout.addWidget(self.source_edit)
        src_layout.addWidget(src_btn)
        layout.addLayout(src_layout)

        layout.addWidget(QLabel("Куда сохранить архив:"))
        dst_layout = QHBoxLayout()
        self.target_edit = QLineEdit()
        self.target_edit.setStyleSheet(INPUT_STYLE)
        dst_btn = QPushButton("Обзор")
        dst_btn.clicked.connect(self.browse_target)
        dst_layout.addWidget(self.target_edit)
        dst_layout.addWidget(dst_btn)
        layout.addLayout(dst_layout)

        layout.addWidget(QLabel("Пароль (необязательно):"))
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_edit.setStyleSheet(INPUT_STYLE)
        layout.addWidget(self.password_edit)

        archive_btn = QPushButton("АРХИВИРОВАТЬ")
        archive_btn.setStyleSheet(MAIN_BUTTON_STYLE)
        archive_btn.clicked.connect(self.run_archive)
        layout.addWidget(archive_btn, alignment=Qt.AlignmentFlag.AlignCenter)

    def browse_source(self):
        path = QFileDialog.getExistingDirectory(self, "Выберите папку для архивации")
        if path:
            self.source_edit.setText(path)

    def browse_target(self):
        path = QFileDialog.getExistingDirectory(self, "Выберите папку назначения")
        if path:
            self.target_edit.setText(path)

    def run_archive(self):
        source = self.source_edit.text().strip()
        target = self.target_edit.text().strip()
        password = self.password_edit.text().strip() or None
        if not source or not target:
            show_error(self, "Ошибка", "Укажите папку для архивации и папку назначения")
            return
        if not os.path.exists(source):
            show_error(self, "Ошибка", f"Исходная папка не существует:\n{source}")
            return

        # Прогресс-диалог
        self.progress_dialog = ProgressDialog(self)
        self.progress_dialog.show()

        # Запуск архивациb в отдельном потоке
        self.worker = ArchiveWorker(ArchiveEngine.manual_archive, source, target, password)
        self.worker.progress.connect(self.progress_dialog.set_value)
        self.worker.finished.connect(self.on_archive_finished)
        self.worker.start()

    def on_archive_finished(self, result, success, error_msg):
        self.progress_dialog.accept()
        if success:
            if self.history_logger:
                self.history_logger.log(
                    scenario_id=0,
                    operation="Ручная архивация",
                    status="УСПЕШНО",
                    details=f"Создан архив: {result}"
                )
            show_info(self, "Успех", f"Архив создан:\n{result}")
            self.accept()
        else:
            if self.history_logger:
                self.history_logger.log(
                    scenario_id=0,
                    operation="Ручная архивация",
                    status="ОШИБКА",
                    details=error_msg
                )
            show_error(self, "Ошибка", f"Не удалось создать архив:\n{error_msg}")