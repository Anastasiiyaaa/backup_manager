# backup_manager
Учебный проект: "Десктопное приложение автоматической архивации файлов"

## Стек технологий
- **Python 3**
- **PyQt6** — графический интерфейс
- **SQLite (`sqlite3`)** — хранение сценариев и истории операций
- **pyzipper** — создание архивов, в т.ч. с паролем
- **schedule** — планировщик запуска задач по расписанию
- **threading / tempfile / shutil** — стандартная библиотека для работы с потоками и файлами

## Возможности приложения
- Создание и управление сценариями архивации (набор настроек: что архивировать, куда сохранять, расписание, пароль)
- Автоматический запуск архивации по расписанию (`scheduler_service`)
- Ручной запуск архивации (`manual_archive_dialog`)
- Восстановление файлов из архива (`restore_dialog`)
- Просмотр истории операций (`history_logger`, `history_dialog`)
- Отображение прогресса выполнения операций (`progress_dialog`)
- Хранение настроек и сценариев в базе данных SQLite
- Настройка интерфейса и стилей (`styles.py`)

## Структура проекта

```text
.
├── business_logic/          # Бизнес-логика приложения
│   ├── archive_engine.py    # Логика архивации и восстановления
│   ├── history_logger.py    # Логирование истории операций
│   ├── scenario_manager.py  # Управление сценариями архивации
│   └── scheduler_service.py # Планировщик запуска по расписанию
├── database/                # Работа с базой данных SQLite
├── models/
│   └── scenario.py          # Модель сценария архивации
├── ui/                      # Графический интерфейс (PyQt6)
│   ├── main_window.py       # Главное окно
│   ├── create_scenario_dialog.py
│   ├── select_scenario_dialog.py
│   ├── manual_archive_dialog.py
│   ├── restore_dialog.py
│   ├── history_dialog.py
│   ├── progress_dialog.py
│   ├── about_dialog.py
│   ├── dialog_utils.py
│   └── styles.py
├── main.py                  # Точка входа в приложение
├── minus.svg                # Иконка интерфейса
├── plus.svg                 # Иконка интерфейса
└── README.md 
```

## Запуск проекта

1. Убедитесь, что установлен Python 3.10+.
2. Установите зависимости:
   ```bash
   pip install -r requirements.txt 
   ```
3. Запустите приложение из корня проекта:
 ```bash
  python main.py 
  ```
