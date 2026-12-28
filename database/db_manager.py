import sqlite3
import os
import sys

class DBManager:
    def __init__(self, db_name="archive_manager.db"):
        if getattr(sys, 'frozen', False):
            app_dir = os.path.dirname(sys.executable)
        else:
            app_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = os.path.join(app_dir, db_name)
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.create_tables()

    def create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS scenarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                source_path TEXT,
                target_path TEXT NOT NULL,
                schedule_date TEXT,
                schedule_time TEXT,
                filter_recent INTEGER DEFAULT 0,
                filter_name_pattern TEXT,
                filter_extension TEXT,
                password TEXT,
                versioning INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS scenario_sources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scenario_id INTEGER NOT NULL,
                path TEXT NOT NULL,
                FOREIGN KEY (scenario_id) REFERENCES scenarios(id) ON DELETE CASCADE
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scenario_id INTEGER,
                operation TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT,
                details TEXT,
                FOREIGN KEY(scenario_id) REFERENCES scenarios(id) ON DELETE SET NULL
            )
        ''')

        # Миграция новых столбцов
        for col, col_def in [
            ("repeat_unit", "TEXT"),
            ("repeat_interval", "INTEGER DEFAULT 0"),
            ("next_run", "TEXT"),
            ("last_success_run", "TEXT"),
            ("version_limit", "INTEGER DEFAULT 0"),
            ("overwrite", "INTEGER DEFAULT 0")
        ]:
            try:
                cursor.execute(f"ALTER TABLE scenarios ADD COLUMN {col} {col_def}")
            except:
                pass

        self.conn.commit()

    def get_connection(self):
        return self.conn