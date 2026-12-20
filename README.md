# Taskem-all

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![PyQt6](https://img.shields.io/badge/PyQt6-41CD52?logo=qt&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-D71F00?logo=sqlalchemy&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-0A9EDC?logo=pytest&logoColor=white)
![ruff](https://img.shields.io/badge/ruff-D7FF64?logo=ruff&logoColor=black)
![CI](https://github.com/Taskem-all/Taskem-all/actions/workflows/ci.yml/badge.svg)

Taskem-all is a desktop task manager for Linux and Windows. Tasks, projects, a Kanban board and a calendar with the weather forecast, all stored locally. No account and no internet needed, except for the forecast.

**Quick start**

```
pip install -r requirements.txt
python -m taskem_all
```

Full instructions are in [Install and run](#install-and-run).

| Tasks | Kanban | Calendar |
|---|---|---|
| ![Tasks](docs/tasks.png) | ![Kanban](docs/kanban.png) | ![Calendar](docs/calendar.png) |

Taskem-all is a desktop task manager for Linux and Windows. It lets you keep tasks in projects, follow them on a Kanban board, see them on a calendar and check the weather forecast for the day a task is due.dw

Source code: https://github.com/Taskem-all/Taskem-all

## Features

- Tasks with title, notes, priority and due date
- Projects with an Inbox and a progress bar
- Today page with tasks due today, overdue and urgent
- Kanban board (To do, In progress, Done)
- Calendar with the tasks of each day and the weather forecast
- Settings for the forecast (on or off, latitude, longitude)

## Technologies

- Python 3.11 or newer
- PyQt6 for the interface
- SQLAlchemy 2 with SQLite for the database
- Open-Meteo for the weather forecast (free, no API key)
- pytest for tests, ruff for style checks, GitHub Actions for CI

## Structure

The code has three layers. Each layer uses only the one below it.

```
taskem_all/
    ui/          windows, pages and dialogs (PyQt6)
    logic.py     rules for tasks and projects
    stats.py     helper functions (overdue, urgent, progress)
    weather.py   forecast from Open-Meteo
    settings.py  settings saved in settings.json
    database.py  models connection and tables (SQLite)
tests/           automatic tests
run.py           entry point used to build the executable
```

```mermaid
flowchart TD
    UI[Interface: PyQt6 pages and dialogs] --> Logic[Logic: tasks, projects, stats]
    Logic --> DB[(SQLite via SQLAlchemy)]
    UI --> Weather[Open-Meteo forecast]
```

## Install and run

Clone the repository, then in the project folder:

```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m taskem_all
```

The repository can be cloned with `git clone https://github.com/Taskem-all/Taskem-all.git`.

The database and `settings.json` are saved in the hidden folder `.taskem-all/` inside the project. They are created on the first run. If the database was created by an older version of the app and the app fails with `no such column`, delete `.taskem-all/taskem.db` and start again.

## How to use

- **Tasks**: add, edit and delete tasks, search them, filter by project and mark them as done.
- **Projects**: pick a project to see its tasks and progress. Deleting a project that has tasks asks if they should move to the Inbox or be deleted.
- **Kanban**: drag a task between the columns to change its status.
- **Calendar**: click a day to see its tasks and the forecast. The forecast works only for the next 15 days and needs an internet connection.
- **Settings**: turn the forecast off or change the location (default is Bucharest).

## Tests

```
pytest
ruff check .
```

The logic, the settings, the weather and the helper functions have automatic tests. The pages are tested by hand on Ubuntu and Windows.

## Build an executable (optional)

The app can be packed into a single program with PyInstaller. It builds only for the system you run it on: build on Windows to get a `.exe`, and on Linux to get a Linux binary.

```
pip install pyinstaller
pyinstaller --onefile --windowed --name Taskem-all run.py
```

The program is created in the `dist/` folder as `Taskem-all` (`Taskem-all.exe` on Windows). Run it from a normal folder, for example the Desktop. The database and `settings.json` are saved in a `.taskem-all` folder next to the program.

## Contributions

**Egor Chimacovschi** ([egorchimacovschi](https://github.com/egorchimacovschi))
- Main window and menu
- Projects page (Inbox, progress, add and delete)
- Calendar page with the forecast loader that runs in a background thread
- Kanban page
- Weather module (`weather.py`) and settings (`settings.py`, Settings page)
- Helper functions (`stats.py`) and tests for weather, settings and stats

**Vitalie Fuior** ([FuiorV](https://github.com/FuiorV))
- Database models and connection
- Logic for tasks and projects
- Task dialog
- Tasks page and Today page
- Tests for the database and the logic
- Project setup and CI

## Difficulties and solutions

<details>
<summary>Difficulties and solutions</summary>

- **The window froze while loading the forecast.** The request to Open-Meteo can take seconds. It now runs in a background thread (`QRunnable` with `QThreadPool`) and the page shows the text when it arrives. If the user selects another day in the meantime, the late answer is ignored.
- **The forecast is not always available.** The service has data only for about 15 days and can be down. Any error returns `None`, and the page just shows no forecast instead of an error.
- **Working in two on one repository.** Each of us used a personal branch and pull requests into `main`, and CI (ruff and pytest) had to pass before a merge.

</details>