from models.scenario import Scenario

class ScenarioManager:
    def __init__(self, db_manager):
        self.db = db_manager

    def create_scenario(self, scenario):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        next_run = None
        if scenario.repeat_unit and scenario.repeat_unit != 'none':
            if scenario.schedule_date and scenario.schedule_time:
                next_run = f"{scenario.schedule_date} {scenario.schedule_time}"
        cursor.execute('''
            INSERT INTO scenarios (name, source_path, target_path, schedule_date, schedule_time,
                                  filter_recent, filter_name_pattern, filter_extension,
                                  password, versioning, repeat_unit, repeat_interval, next_run, version_limit, overwrite)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (scenario.name, "", scenario.target_path,
              scenario.schedule_date, scenario.schedule_time,
              int(scenario.filter_recent), scenario.filter_name_pattern,
              scenario.filter_extension, scenario.password,
              int(scenario.versioning),
              scenario.repeat_unit if scenario.repeat_unit else None,
              scenario.repeat_interval,
              next_run,
              scenario.version_limit,
              int(scenario.overwrite)))
        scenario_id = cursor.lastrowid
        self._save_sources(cursor, scenario_id, scenario.sources)
        conn.commit()
        return scenario_id

    def update_scenario(self, scenario):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        next_run = None
        if scenario.repeat_unit and scenario.repeat_unit != 'none':
            if scenario.schedule_date and scenario.schedule_time:
                next_run = f"{scenario.schedule_date} {scenario.schedule_time}"
        cursor.execute('''
            UPDATE scenarios SET name=?, source_path=?, target_path=?, schedule_date=?, schedule_time=?,
                                filter_recent=?, filter_name_pattern=?, filter_extension=?,
                                password=?, versioning=?, repeat_unit=?, repeat_interval=?, next_run=?,
                                version_limit=?, overwrite=?
            WHERE id=?
        ''', (scenario.name, "", scenario.target_path,
              scenario.schedule_date, scenario.schedule_time,
              int(scenario.filter_recent), scenario.filter_name_pattern,
              scenario.filter_extension, scenario.password,
              int(scenario.versioning),
              scenario.repeat_unit if scenario.repeat_unit else None,
              scenario.repeat_interval,
              next_run,
              scenario.version_limit,
              int(scenario.overwrite),
              scenario.id))
        cursor.execute("DELETE FROM scenario_sources WHERE scenario_id=?", (scenario.id,))
        self._save_sources(cursor, scenario.id, scenario.sources)
        conn.commit()

    def delete_scenario(self, scenario_id):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM scenarios WHERE id=?", (scenario_id,))
        conn.commit()

    def get_all_scenarios(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM scenarios ORDER BY created_at DESC")
        rows = cursor.fetchall()
        scenarios = []
        for row in rows:
            s = self._row_to_scenario(row)
            s.sources = self._load_sources(cursor, s.id)
            if not s.sources and s.source_path:
                s.sources = [s.source_path]
            scenarios.append(s)
        return scenarios

    def get_due_scenarios(self):
        import datetime
        now = datetime.datetime.now()
        current_date = now.strftime("%Y-%m-%d")
        current_time = now.strftime("%H:%M")

        conn = self.db.get_connection()
        cursor = conn.cursor()
        # Одноразовые
        cursor.execute('''
            SELECT * FROM scenarios
            WHERE (repeat_unit IS NULL OR repeat_unit = 'none')
              AND schedule_date <= ? AND schedule_time <= ?
              AND schedule_date IS NOT NULL AND schedule_time IS NOT NULL
        ''', (current_date, current_time))
        rows_one_shot = cursor.fetchall()

        # Периодические
        now_str = now.strftime("%Y-%m-%d %H:%M")
        cursor.execute('''
            SELECT * FROM scenarios
            WHERE repeat_unit IS NOT NULL AND repeat_unit != 'none'
              AND next_run IS NOT NULL AND next_run <= ?
        ''', (now_str,))
        rows_recur = cursor.fetchall()

        due = []
        for rows in (rows_one_shot, rows_recur):
            for row in rows:
                s = self._row_to_scenario(row)
                s.sources = self._load_sources(cursor, s.id)
                if not s.sources and s.source_path:
                    s.sources = [s.source_path]
                due.append(s)
        return due

    def _row_to_scenario(self, row):
        return Scenario(
            id=row['id'],
            name=row['name'],
            source_path=row['source_path'] if row['source_path'] else "",
            target_path=row['target_path'],
            schedule_date=row['schedule_date'],
            schedule_time=row['schedule_time'],
            filter_recent=bool(row['filter_recent']),
            filter_name_pattern=row['filter_name_pattern'] or "",
            filter_extension=row['filter_extension'] or "",
            password=row['password'] or "",
            versioning=bool(row['versioning']),
            repeat_unit=row['repeat_unit'],
            repeat_interval=row['repeat_interval'] if row['repeat_interval'] is not None else 0,
            next_run=row['next_run'],
            last_success_run=row['last_success_run'],
            version_limit=row['version_limit'] if row['version_limit'] is not None else 0,
            overwrite=bool(row['overwrite']) if row['overwrite'] is not None else False
        )

    def update_last_success_run(self, scenario_id, timestamp_str):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE scenarios SET last_success_run=? WHERE id=?", (timestamp_str, scenario_id))
        conn.commit()

    def update_next_run(self, scenario_id, next_run_str):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE scenarios SET next_run=? WHERE id=?", (next_run_str, scenario_id))
        conn.commit()

    def _save_sources(self, cursor, scenario_id, sources):
        for path in sources:
            if path.strip():
                cursor.execute("INSERT INTO scenario_sources (scenario_id, path) VALUES (?, ?)",
                               (scenario_id, path.strip()))

    def _load_sources(self, cursor, scenario_id):
        cursor.execute("SELECT path FROM scenario_sources WHERE scenario_id=?", (scenario_id,))
        return [row['path'] for row in cursor.fetchall()]