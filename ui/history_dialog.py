import csv
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
                             QPushButton, QFileDialog, QMessageBox, QHeaderView, QLabel, QWidget, QSizePolicy)
from PyQt6.QtCore import Qt
from business_logic.history_logger import HistoryLogger
from ui.styles import MAIN_BUTTON_STYLE
from ui.dialog_utils import show_info, show_error, show_confirm

class HistoryDialog(QDialog):
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.logger = HistoryLogger(db_manager)
        self.setWindowTitle("История операций")
        self.resize(650, 400)
        self.setStyleSheet("background-color: white;")
        layout = QVBoxLayout(self)

        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Дата/Время", "Сценарий", "Статус"])
        self.table.verticalHeader().setVisible(False)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        self.refresh_table()

        layout.addWidget(self.table)

        btn_layout = QHBoxLayout()
        export_btn = QPushButton("Экспорт в CSV")
        export_btn.setStyleSheet(MAIN_BUTTON_STYLE)
        export_btn.clicked.connect(self.export_csv)
        clear_btn = QPushButton("Очистить историю")
        clear_btn.setStyleSheet(MAIN_BUTTON_STYLE)
        clear_btn.clicked.connect(self.clear_history)
        close_btn = QPushButton("Закрыть")
        close_btn.setStyleSheet(MAIN_BUTTON_STYLE)
        close_btn.clicked.connect(self.close)
        btn_layout.addWidget(export_btn)
        btn_layout.addWidget(clear_btn)
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)

    def refresh_table(self):
        data = self.logger.get_history()
        self.table.setRowCount(len(data))
        for i, row in enumerate(data):
            # Дата/Время 
            date_item = QTableWidgetItem(str(row[0]))
            date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 0, date_item)

            # Сценарий
            scenario_item = QTableWidgetItem(str(row[1]))
            scenario_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 1, scenario_item)

            # Статус
            status_text = str(row[2]).strip()
            label = QLabel(status_text)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setContentsMargins(6, 2, 6, 2)

            if "УСПЕШНО" in status_text.upper():
                label.setStyleSheet(
                    "background-color: #36E5B4; color: #1A4D3B; font-weight: bold; border-radius: 4px;"
                )
            elif "ОШИБКА" in status_text.upper():
                label.setStyleSheet(
                    "background-color: #FF769D; color: white; font-weight: bold; border-radius: 4px;"
                )
            else:
                label.setStyleSheet(
                    "background-color: transparent; color: black;"
                )

            label.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)
            label.adjustSize()

            container = QWidget()
            container_layout = QHBoxLayout(container)
            container_layout.setContentsMargins(0, 0, 0, 0)
            container_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            container_layout.addWidget(label)
            self.table.setCellWidget(i, 2, container)

    def export_csv(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить историю", "history.csv",
            "CSV Files (*.csv);;All Files (*.*)"
        )
        if not file_path:
            return
        try:
            with open(file_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
                writer = csv.writer(csvfile, delimiter=';')
                writer.writerow(["Дата/Время", "Сценарий", "Статус"])
                for row in range(self.table.rowCount()):
                    date = self.table.item(row, 0).text() if self.table.item(row, 0) else ""
                    scenario = self.table.item(row, 1).text() if self.table.item(row, 1) else ""
                    container = self.table.cellWidget(row, 2)
                    if container:
                        label = container.findChild(QLabel)
                        status = label.text() if label else ""
                    else:
                        status = ""
                    writer.writerow([date, scenario, status])
            show_info(self, "Успех", f"История экспортирована в {file_path}")
        except Exception as e:
            show_error(self, "Ошибка", f"Не удалось экспортировать: {str(e)}")

    def clear_history(self):
        if show_confirm(self, "Подтверждение", "Вы уверены, что хотите удалить всю историю операций?"):
            self.logger.clear_history()
            self.refresh_table()
            show_info(self, "Успех", "История очищена")