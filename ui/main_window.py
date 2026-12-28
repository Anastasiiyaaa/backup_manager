import sys
import os
from PyQt6.QtWidgets import (QMainWindow, QVBoxLayout, QWidget,
                             QLabel, QPushButton, QMessageBox, QSystemTrayIcon, QMenu)
from PyQt6.QtGui import QAction, QFontDatabase, QFont
from PyQt6.QtCore import Qt, pyqtSignal

from database.db_manager import DBManager
from business_logic.scenario_manager import ScenarioManager
from business_logic.history_logger import HistoryLogger
from business_logic.archive_engine import ArchiveEngine
from business_logic.scheduler_service import SchedulerService

from ui.create_scenario_dialog import CreateScenarioDialog
from ui.select_scenario_dialog import SelectScenarioDialog
from ui.manual_archive_dialog import ManualArchiveDialog
from ui.restore_dialog import RestoreDialog
from ui.history_dialog import HistoryDialog
from ui.about_dialog import AboutDialog
from ui.styles import MAIN_BUTTON_STYLE, WINDOW_STYLE, TITLE_STYLE

class ArchiveManagerApp(QMainWindow):
    show_notification = pyqtSignal(str, str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Менеджер архивации")
        self.resize(700, 550)
        self.setStyleSheet(WINDOW_STYLE)

        font_path = os.path.join(os.path.dirname(__file__), "..", "JejuMyeongjo.ttf")
        if os.path.exists(font_path):
            QFontDatabase.addApplicationFont(font_path)

        self.db_manager = DBManager()
        self.scenario_manager = ScenarioManager(self.db_manager)
        self.history_logger = HistoryLogger(self.db_manager, log_dir=os.path.dirname(self.db_manager.db_path))

        # Трей
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(self.style().standardIcon(self.style().StandardPixmap.SP_ComputerIcon))
        self.tray_icon.setToolTip("Менеджер архивации")
        tray_menu = QMenu()
        restore_action = QAction("Развернуть", self)
        restore_action.triggered.connect(self.show_window)
        quit_action = QAction("Выход", self)
        quit_action.triggered.connect(self.quit_app)
        tray_menu.addAction(restore_action)
        tray_menu.addAction(quit_action)
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self.on_tray_activated)
        self.tray_icon.show()
        self.show_notification.connect(self._on_show_notification)

        # Планировщик
        self.scheduler = SchedulerService(
            scenario_manager=self.scenario_manager,
            archive_engine=ArchiveEngine(),
            history_logger=self.history_logger
        )
        self.scheduler.notify_callback = self.show_notification.emit
        self.scheduler.start()

        self.init_ui()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        outer_layout = QVBoxLayout(central)
        outer_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        container = QWidget()
        container.setFixedWidth(400)
        container_layout = QVBoxLayout(container)
        container_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        container_layout.setSpacing(15)

        # Заголовок
        title = QLabel("Менеджер архивации")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(TITLE_STYLE)
        container_layout.addWidget(title)

        buttons = [
            ("Создать сценарий", self.open_create_scenario),
            ("Выбрать сценарий", self.open_select_scenario),
            ("Ручная архивация", self.open_manual_archive),
            ("Восстановление", self.open_restore),
            ("История операций", self.open_history),
            ("О программе", self.open_about),
            ("Выход", self.close)
        ]

        for text, handler in buttons:
            btn = QPushButton(text)
            btn.setStyleSheet(MAIN_BUTTON_STYLE)
            btn.setFixedSize(280, 45)
            btn.clicked.connect(handler)
            container_layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignCenter)

        outer_layout.addWidget(container, alignment=Qt.AlignmentFlag.AlignCenter)

    def open_create_scenario(self):
        dialog = CreateScenarioDialog(self.scenario_manager, self)
        if dialog.exec():
            QMessageBox.information(self, "Успех", "Создан новый сценарий")

    def open_select_scenario(self):
        dialog = SelectScenarioDialog(
            self.scenario_manager, self,
            archive_engine=ArchiveEngine(),
            history_logger=self.history_logger
        )
        dialog.exec()

    def open_manual_archive(self):
        dialog = ManualArchiveDialog(self, history_logger=self.history_logger)
        dialog.exec()

    def open_restore(self):
        dialog = RestoreDialog(self)
        dialog.exec()

    def open_history(self):
        dialog = HistoryDialog(self.db_manager, self)
        dialog.exec()

    def open_about(self):
        dialog = AboutDialog(self)
        dialog.exec()

    def closeEvent(self, event):
        if self.tray_icon.isVisible():
            event.ignore()
            self.hide()
            self.tray_icon.showMessage("Менеджер архивации",
                                       "Программа свёрнута в трей",
                                       QSystemTrayIcon.MessageIcon.Information, 2000)
        else:
            self.quit_app()

    def show_window(self):
        self.show()
        self.activateWindow()

    def on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show_window()

    def quit_app(self):
        if hasattr(self, 'scheduler'):
            self.scheduler.stop()
        self.tray_icon.hide()
        sys.exit(0)

    def _on_show_notification(self, title, message):
        self.tray_icon.showMessage(title, message, QSystemTrayIcon.MessageIcon.Information, 5000)