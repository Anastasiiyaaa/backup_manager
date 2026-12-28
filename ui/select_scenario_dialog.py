import re
import datetime
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QListWidget,
                             QLabel, QPushButton, QMessageBox)
from PyQt6.QtCore import Qt
from ui.styles import LIST_STYLE, MAIN_BUTTON_STYLE
from ui.create_scenario_dialog import CreateScenarioDialog
from ui.progress_dialog import ProgressDialog, ArchiveWorker
from ui.dialog_utils import show_info, show_error, show_confirm

class SelectScenarioDialog(QDialog):
    def __init__(self, scenario_manager, parent=None, 
                 archive_engine=None, history_logger=None):
        super().__init__(parent)
        self.scenario_manager = scenario_manager
        self.archive_engine = archive_engine
        self.history_logger = history_logger
        self.setWindowTitle("Выбор сценария")
        self.resize(700, 450)
        self.setStyleSheet("background-color: white;")
        self.current_scenario_id = None
        self.init_ui()
        self.refresh_list()

    def init_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setSpacing(15)

        # Список слева
        list_widget = QListWidget()
        list_widget.setStyleSheet(LIST_STYLE)
        list_widget.setFixedWidth(250)
        list_widget.itemClicked.connect(self.show_details)
        self.list_widget = list_widget
        main_layout.addWidget(list_widget)

        # Правая часть (информация + кнопки)
        right_panel = QVBoxLayout()
        right_panel.setSpacing(10)

        self.detail_label = QLabel("")
        self.detail_label.setStyleSheet("font-size: 14px; padding: 8px; border: 1px solid #BDC3C7; border-radius: 4px;")
        self.detail_label.setWordWrap(True)
        self.detail_label.setAlignment(Qt.AlignmentFlag.AlignTop)
        right_panel.addWidget(self.detail_label, stretch=1)

        # Горизонтальный блок кнопок
        btn_layout = QHBoxLayout()
        btn_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        btn_layout.setSpacing(10)

        self.run_btn = QPushButton("ВЫПОЛНИТЬ СЕЙЧАС")
        self.run_btn.setStyleSheet(MAIN_BUTTON_STYLE + " font-size: 11px; padding: 6px 12px;")
        self.run_btn.clicked.connect(self.run_now)
        self.run_btn.setEnabled(False)

        self.edit_btn = QPushButton("РЕДАКТИРОВАТЬ")
        self.edit_btn.setStyleSheet(MAIN_BUTTON_STYLE + " font-size: 11px; padding: 6px 12px;")
        self.edit_btn.clicked.connect(self.edit_selected)
        self.edit_btn.setEnabled(False)

        self.delete_btn = QPushButton("УДАЛИТЬ")
        self.delete_btn.setStyleSheet(MAIN_BUTTON_STYLE + " font-size: 11px; padding: 6px 12px;")
        self.delete_btn.clicked.connect(self.delete_selected)
        self.delete_btn.setEnabled(False)

        self.close_btn = QPushButton("ЗАКРЫТЬ")
        self.close_btn.setStyleSheet(MAIN_BUTTON_STYLE + " font-size: 11px; padding: 6px 12px;")
        self.close_btn.clicked.connect(self.close)

        btn_layout.addWidget(self.run_btn)
        btn_layout.addWidget(self.edit_btn)
        btn_layout.addWidget(self.delete_btn)
        btn_layout.addWidget(self.close_btn)

        right_panel.addLayout(btn_layout)
        main_layout.addLayout(right_panel)

    def refresh_list(self):
        self.list_widget.clear()
        scenarios = self.scenario_manager.get_all_scenarios()
        for s in scenarios:
            self.list_widget.addItem(f"{s.name}  (ID:{s.id})")
        self.current_scenario_id = None
        self.detail_label.setText("")
        self.run_btn.setEnabled(False)
        self.edit_btn.setEnabled(False)
        self.delete_btn.setEnabled(False)

    def show_details(self, item):
        match = re.search(r"ID:(\d+)", item.text())
        if not match:
            return
        sc_id = int(match.group(1))
        self.current_scenario_id = sc_id
        scenarios = self.scenario_manager.get_all_scenarios()
        scenario = next((s for s in scenarios if s.id == sc_id), None)
        if not scenario:
            return
        info = (
            f"Имя: {scenario.name}\n"
            f"Источники: {', '.join(scenario.sources) if scenario.sources else scenario.source_path}\n"
            f"Назначение: {scenario.target_path}\n"
            f"Дата: {scenario.schedule_date}\n"
            f"Время: {scenario.schedule_time}\n"
            f"Повтор: {'Да' if scenario.repeat_unit else 'Нет'}\n"
            f"Инкрементальное: {'Да' if scenario.filter_recent else 'Нет'}\n"
            f"Версионное: {'Да' if scenario.versioning else 'Нет'}\n"
            f"Пароль: {'Да' if scenario.password else 'Нет'}"
        )
        self.detail_label.setText(info)
        self.run_btn.setEnabled(True)
        self.edit_btn.setEnabled(True)
        self.delete_btn.setEnabled(True)

    def run_now(self):
        if not self.current_scenario_id:
            return
        scenarios = self.scenario_manager.get_all_scenarios()
        scenario = next((s for s in scenarios if s.id == self.current_scenario_id), None)
        if not scenario:
            return

        progress = ProgressDialog(self)
        progress.show()

        self.worker = ArchiveWorker(self.archive_engine.create_archive, scenario)
        self.worker.progress.connect(progress.set_value)
        self.worker.finished.connect(lambda result, success, error: self.on_run_finished(
            result, success, error, scenario, progress))
        self.worker.start()

    def on_run_finished(self, result, success, error, scenario, progress_dialog):
        progress_dialog.accept()
        if success:
            now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.scenario_manager.update_last_success_run(scenario.id, now_str)
            if self.history_logger:
                self.history_logger.log(
                    scenario_id=scenario.id,
                    operation="Ручной запуск",
                    status="УСПЕШНО",
                    details=f"Архив: {result}"
                )
            show_info(self, "Успех", f"Сценарий выполнен.\nАрхив: {result}")
        else:
            if self.history_logger:
                self.history_logger.log(
                    scenario_id=scenario.id,
                    operation="Ручной запуск",
                    status="ОШИБКА",
                    details=error
                )
            show_error(self, "Ошибка", f"Ошибка выполнения:\n{error}")

    def edit_selected(self):
        if not self.current_scenario_id:
            return
        dialog = CreateScenarioDialog(self.scenario_manager, parent=self, scenario_id=self.current_scenario_id)
        if dialog.exec():
            self.refresh_list()
            for i in range(self.list_widget.count()):
                item = self.list_widget.item(i)
                if f"ID:{self.current_scenario_id})" in item.text():
                    self.list_widget.setCurrentItem(item)
                    self.show_details(item)
                    break
            show_info(self, "Успех", "Сценарий обновлён")

    def delete_selected(self):
        if not self.current_scenario_id:
            return
        if show_confirm(self, "Подтверждение", "Вы уверены, что хотите удалить сценарий?"):
            self.scenario_manager.delete_scenario(self.current_scenario_id)
            self.refresh_list()
            show_info(self, "Успех", "Сценарий удалён")