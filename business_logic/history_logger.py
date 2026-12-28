import os
from datetime import datetime

class HistoryLogger:
    def __init__(self, db_manager, log_dir=None):
        self.db = db_manager
        if log_dir:
            self.log_dir = log_dir
        else:
            self.log_dir = os.path.dirname(self.db.db_path)
        self.log_file = os.path.join(self.log_dir, "archive_manager.log")

    def log(self, scenario_id, operation, status, details=""):
        # Запись в БД
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO history (scenario_id, operation, timestamp, status, details)
            VALUES (?, ?, datetime('now','localtime'), ?, ?)
        ''', (scenario_id, operation, status, details))
        conn.commit()

        # Запись в файл
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = f"{now_str} | {operation} | scenario_id={scenario_id} | {status} | {details}\n"
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(line)
        except PermissionError:
            pass

    def get_history(self, limit=100):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT history.timestamp, COALESCE(scenarios.name, 'Ручная') AS scenario_name, history.status
            FROM history
            LEFT JOIN scenarios ON history.scenario_id = scenarios.id
            ORDER BY history.timestamp DESC
            LIMIT ?
        ''', (limit,))
        return cursor.fetchall()

    def clear_history(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM history")
        conn.commit()
        try:
            with open(self.log_file, 'w', encoding='utf-8') as f:
                f.write('')
        except PermissionError:
            pass