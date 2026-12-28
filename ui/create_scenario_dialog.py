from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLineEdit,
                             QPushButton, QCheckBox, QComboBox, QSpinBox,
                             QDateEdit, QTimeEdit, QLabel, QMessageBox, QFileDialog,
                             QScrollArea, QWidget)
from PyQt6.QtCore import Qt, QDate, QTime
from models.scenario import Scenario
from ui.styles import MAIN_BUTTON_STYLE, INPUT_STYLE, CHECKBOX_STYLE, CALENDAR_STYLE, TIME_EDIT_STYLE
from ui.dialog_utils import show_error, show_info

class CreateScenarioDialog(QDialog):
    def __init__(self, scenario_manager, parent=None, scenario_id=None):
        super().__init__(parent)
        self.scenario_manager = scenario_manager
        self.scenario_id = scenario_id
        self.editing = (scenario_id is not None)
        self.setWindowTitle("Редактирование сценария" if self.editing else "Создание сценария")
        self.resize(550, 800)
        self.setStyleSheet("background-color: white;" + CALENDAR_STYLE)
        self.source_widgets = []
        self.init_ui()
        if self.editing:
            self.load_scenario()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setSpacing(10)

        # Имя
        layout.addWidget(QLabel("Введите имя сценария:"))
        self.name_edit = QLineEdit()
        self.name_edit.setStyleSheet(INPUT_STYLE)
        layout.addWidget(self.name_edit)

        # Папки-источники
        layout.addWidget(QLabel("Папки для архивации:"))
        self.sources_area = QVBoxLayout()
        layout.addLayout(self.sources_area)
        add_src_btn = QPushButton("+ Добавить папку")
        add_src_btn.setStyleSheet(MAIN_BUTTON_STYLE)
        add_src_btn.clicked.connect(self.add_source_field)
        layout.addWidget(add_src_btn)

        # Путь назначения
        layout.addWidget(QLabel("Путь назначения:"))
        dst_layout = QHBoxLayout()
        self.target_edit = QLineEdit()
        self.target_edit.setStyleSheet(INPUT_STYLE)
        dst_btn = QPushButton("Обзор")
        dst_btn.clicked.connect(self.browse_target)
        dst_layout.addWidget(self.target_edit)
        dst_layout.addWidget(dst_btn)
        layout.addLayout(dst_layout)

        # Дата и время первого запуска
        layout.addWidget(QLabel("Дата первого запуска:"))
        self.date_edit = QDateEdit(calendarPopup=True)
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setStyleSheet(INPUT_STYLE)
        layout.addWidget(self.date_edit)

        layout.addWidget(QLabel("Время первого запуска:"))
        self.time_edit = QTimeEdit()
        self.time_edit.setTime(QTime.currentTime())
        self.time_edit.setStyleSheet(INPUT_STYLE + TIME_EDIT_STYLE)
        layout.addWidget(self.time_edit)

        # Периодичность
        self.repeat_check = QCheckBox("Повторять")
        self.repeat_check.setStyleSheet(CHECKBOX_STYLE)
        self.repeat_check.toggled.connect(self.on_repeat_toggled)
        layout.addWidget(self.repeat_check)

        self.repeat_group = QWidget()
        repeat_layout = QHBoxLayout(self.repeat_group)
        repeat_layout.setContentsMargins(0,0,0,0)
        self.repeat_unit_combo = QComboBox()
        self.repeat_unit_combo.addItems(["минут", "часов", "дней"])
        self.repeat_value_spin = QSpinBox()
        self.repeat_value_spin.setMinimum(1)
        self.repeat_value_spin.setMaximum(9999)
        self.repeat_value_spin.setValue(1)
        repeat_layout.addWidget(QLabel("Каждые"))
        repeat_layout.addWidget(self.repeat_value_spin)
        repeat_layout.addWidget(self.repeat_unit_combo)
        self.repeat_group.setVisible(False)
        layout.addWidget(self.repeat_group)

        # Сохранять в один файл
        self.overwrite_check = QCheckBox("Сохранять в один файл")
        self.overwrite_check.setStyleSheet(CHECKBOX_STYLE)
        layout.addWidget(self.overwrite_check)

        # Инкрементальное копирование
        self.incremental_check = QCheckBox("Инкрементальное копирование")
        self.incremental_check.setStyleSheet(CHECKBOX_STYLE)
        layout.addWidget(self.incremental_check)

        # Фильтры
        layout.addWidget(QLabel("Фильтры:"))
        self.filter_name = QLineEdit()
        self.filter_name.setPlaceholderText("Имя файла содержит...")
        self.filter_name.setStyleSheet(INPUT_STYLE)
        layout.addWidget(self.filter_name)
        self.filter_ext = QLineEdit()
        self.filter_ext.setPlaceholderText("Расширение (например, .txt)")
        self.filter_ext.setStyleSheet(INPUT_STYLE)
        layout.addWidget(self.filter_ext)

        # Версионное и лимит версий
        self.versioning = QCheckBox("Версионное")
        self.versioning.setStyleSheet(CHECKBOX_STYLE)
        self.versioning.setChecked(True)
        self.versioning.toggled.connect(self.on_versioning_toggled)
        layout.addWidget(self.versioning)

        self.version_limit_label = QLabel("Хранить версий:")
        self.version_limit_spin = QSpinBox()
        self.version_limit_spin.setMinimum(0)
        self.version_limit_spin.setMaximum(999)
        self.version_limit_spin.setValue(5)
        self.version_limit_spin.setToolTip("0 – без ограничения")
        layout.addWidget(self.version_limit_label)
        layout.addWidget(self.version_limit_spin)

        # Пароль
        layout.addWidget(QLabel("Пароль для архива (необязательно):"))
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_edit.setPlaceholderText("Оставьте пустым, если не нужен")
        self.password_edit.setStyleSheet(INPUT_STYLE)
        layout.addWidget(self.password_edit)

        # Сохранить
        save_btn = QPushButton("СОХРАНИТЬ")
        save_btn.setStyleSheet(MAIN_BUTTON_STYLE)
        save_btn.clicked.connect(self.save_scenario)
        layout.addWidget(save_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        scroll.setWidget(container)
        main_layout.addWidget(scroll)

        if not self.editing:
            self.add_source_field()

    def add_source_field(self):
        row = QHBoxLayout()
        le = QLineEdit()
        le.setStyleSheet(INPUT_STYLE)
        browse = QPushButton("Обзор")
        browse.clicked.connect(lambda _, l=le: self.browse_source(l))
        remove = QPushButton("✕")
        remove.setFixedWidth(30)
        remove.clicked.connect(lambda: self.remove_source_field(row, le))
        row.addWidget(le)
        row.addWidget(browse)
        row.addWidget(remove)
        self.sources_area.addLayout(row)
        self.source_widgets.append((row, le))

    def remove_source_field(self, layout, le):
        while layout.count():
            item = layout.takeAt(0)
            w = item.widget()
            if w: w.deleteLater()
        self.sources_area.removeItem(layout)
        self.source_widgets = [(ly, l) for (ly, l) in self.source_widgets if l is not le]

    def browse_source(self, line_edit):
        path = QFileDialog.getExistingDirectory(self, "Выберите папку")
        if path:
            line_edit.setText(path)

    def browse_target(self):
        path = QFileDialog.getExistingDirectory(self, "Выберите папку назначения")
        if path:
            self.target_edit.setText(path)

    def on_repeat_toggled(self, checked):
        self.repeat_group.setVisible(checked)

    def on_versioning_toggled(self, checked):
        self.version_limit_label.setVisible(checked)
        self.version_limit_spin.setVisible(checked)

    def load_scenario(self):
        scenarios = self.scenario_manager.get_all_scenarios()
        sc = next((s for s in scenarios if s.id == self.scenario_id), None)
        if not sc:
            show_error(self, "Ошибка", "Сценарий не найден")
            self.reject()
            return
        self.name_edit.setText(sc.name)
        self.target_edit.setText(sc.target_path)
        if sc.schedule_date:
            self.date_edit.setDate(QDate.fromString(sc.schedule_date, "yyyy-MM-dd"))
        if sc.schedule_time:
            self.time_edit.setTime(QTime.fromString(sc.schedule_time, "HH:mm"))
        self.filter_name.setText(sc.filter_name_pattern)
        self.filter_ext.setText(sc.filter_extension)
        self.versioning.setChecked(sc.versioning)
        try:
            ver_limit = int(sc.version_limit) if sc.version_limit is not None else 5
        except (ValueError, TypeError):
            ver_limit = 5
        self.version_limit_spin.setValue(ver_limit)
        self.version_limit_label.setVisible(sc.versioning)
        self.version_limit_spin.setVisible(sc.versioning)
        self.incremental_check.setChecked(sc.filter_recent)
        self.overwrite_check.setChecked(sc.overwrite)

        # Периодичность
        unit_text = sc.repeat_unit
        if unit_text and unit_text not in ('none', '', None):
            self.repeat_check.setChecked(True)
            unit_map = {
                'minute': 0, 'мин': 0, 'минут': 0, 'минута': 0,
                'hour': 1, 'час': 1, 'часов': 1, 'часа': 1,
                'day': 2, 'день': 2, 'дней': 2, 'дня': 2
            }
            idx = unit_map.get(unit_text, 0)
            self.repeat_unit_combo.setCurrentIndex(idx)
            interval = sc.repeat_interval if sc.repeat_interval is not None else 1
            try:
                self.repeat_value_spin.setValue(int(interval))
            except (ValueError, TypeError):
                self.repeat_value_spin.setValue(1)
            self.repeat_group.setVisible(True)
        else:
            self.repeat_check.setChecked(False)
            self.repeat_group.setVisible(False)

        if sc.password:
            self.password_edit.setText(sc.password)

        for src in sc.sources:
            self.add_source_field()
            self.source_widgets[-1][1].setText(src)

    def save_scenario(self):
        name = self.name_edit.text().strip()
        target = self.target_edit.text().strip()
        sources = [le.text().strip() for (_, le) in self.source_widgets if le.text().strip()]
        if not name or not sources or not target:
            show_error(self, "Ошибка", "Заполните все обязательные поля")
            return

        repeat_unit = None
        repeat_interval = 0
        if self.repeat_check.isChecked():
            unit_text = self.repeat_unit_combo.currentText()
            if unit_text in ("минут", "минута", "мин"):
                repeat_unit = "minute"
            elif unit_text in ("часов", "часа", "час"):
                repeat_unit = "hour"
            else:
                repeat_unit = "day"
            repeat_interval = self.repeat_value_spin.value()

        scenario = Scenario(
            name=name,
            source_path="",
            target_path=target,
            schedule_date=self.date_edit.date().toString("yyyy-MM-dd"),
            schedule_time=self.time_edit.time().toString("HH:mm"),
            filter_recent=self.incremental_check.isChecked(),
            filter_name_pattern=self.filter_name.text().strip(),
            filter_extension=self.filter_ext.text().strip(),
            password=self.password_edit.text().strip(),
            versioning=self.versioning.isChecked(),
            sources=sources,
            repeat_unit=repeat_unit,
            repeat_interval=repeat_interval,
            next_run=None,
            last_success_run=None,
            version_limit=self.version_limit_spin.value(),
            overwrite=self.overwrite_check.isChecked()
        )
        try:
            if self.editing:
                scenario.id = self.scenario_id
                self.scenario_manager.update_scenario(scenario)
            else:
                self.scenario_manager.create_scenario(scenario)
            self.accept()
        except Exception as e:
            show_error(self, "Ошибка", f"Не удалось сохранить сценарий :(\n{str(e)}")