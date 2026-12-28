import schedule
import time
import threading
from datetime import datetime, timedelta

class SchedulerService:
    def __init__(self, scenario_manager, archive_engine, history_logger):
        self.scenario_manager = scenario_manager
        self.archive_engine = archive_engine
        self.history_logger = history_logger
        self.running = False
        self.thread = None
        self.notify_callback = None 

    def start(self):
        if self.running:
            return
        self.running = True
        print("[ПЛАНИРОВЩИК] Запущен.")
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False
        print("[ПЛАНИРОВЩИК] Остановлен.")

    def _run_loop(self):
        schedule.every(60).seconds.do(self._check_scenarios)
        print("[ПЛАНИРОВЩИК] Цикл проверки запущен (каждые 60 сек).")
        while self.running:
            schedule.run_pending()
            time.sleep(1)

    def _check_scenarios(self):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Проверяю сценарии...")
        due = self.scenario_manager.get_due_scenarios()
        print(f"   Найдено просроченных сценариев: {len(due)}")
        for scenario in due:
            print(f"   -> Обрабатываю сценарий ID {scenario.id} ({scenario.name})")
            if (scenario.repeat_unit is None or scenario.repeat_unit == 'none') \
               and self._already_executed_today(scenario.id):
                print("      Уже был выполнен сегодня, пропускаю.")
                continue
            try:
                archive_path = self.archive_engine.create_archive(scenario)
                now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                self.history_logger.log(
                    scenario_id=scenario.id,
                    operation="Автоматическая архивация",
                    status="УСПЕШНО",
                    details=f"Архив: {archive_path}"
                )
                self.scenario_manager.update_last_success_run(scenario.id, now_str)
                print(f"      Архив создан: {archive_path}")
                if self.notify_callback:
                    self.notify_callback("Архивация завершена", f"Сценарий '{scenario.name}' успешно выполнен.")
                if scenario.repeat_unit and scenario.repeat_unit != 'none':
                    new_next = self._calc_next_run(scenario)
                    if new_next:
                        self.scenario_manager.update_next_run(scenario.id, new_next)
                        print(f"      Следующий запуск: {new_next}")
            except Exception as e:
                self.history_logger.log(
                    scenario_id=scenario.id,
                    operation="Автоматическая архивация",
                    status="ОШИБКА",
                    details=str(e)
                )
                if self.notify_callback:
                    self.notify_callback("Ошибка архивации", f"Сценарий '{scenario.name}': {str(e)}")
                print(f"      Ошибка: {e}")

    def _already_executed_today(self, scenario_id):
        conn = self.history_logger.db.get_connection()
        cursor = conn.cursor()
        cutoff = datetime.now() - timedelta(hours=23)
        cursor.execute('''
            SELECT COUNT(*) FROM history
            WHERE scenario_id=? AND status='УСПЕШНО' AND timestamp >= ?
        ''', (scenario_id, cutoff.strftime("%Y-%m-%d %H:%M:%S")))
        return cursor.fetchone()[0] > 0

    def _calc_next_run(self, scenario):
        base = scenario.next_run if scenario.next_run else f"{scenario.schedule_date} {scenario.schedule_time}"
        try:
            last_dt = datetime.strptime(base, "%Y-%m-%d %H:%M")
        except:
            return None
        if scenario.repeat_unit == 'minute':
            delta = timedelta(minutes=scenario.repeat_interval)
        elif scenario.repeat_unit == 'hour':
            delta = timedelta(hours=scenario.repeat_interval)
        elif scenario.repeat_unit == 'day':
            delta = timedelta(days=scenario.repeat_interval)
        else:
            return None
        new_dt = last_dt + delta
        return new_dt.strftime("%Y-%m-%d %H:%M")