from PyQt6.QtWidgets import QHBoxLayout, QListWidget, QMainWindow, QStackedWidget, QWidget

from taskem_all.ui.calendar_page import CalendarPage
from taskem_all.ui.kanban_page import KanbanPage
from taskem_all.ui.pages import TasksPage, TodayPage
from taskem_all.ui.projects_page import ProjectsPage
from taskem_all.ui.settings_page import SettingsPage


class MainWindow(QMainWindow):
    """Main window: a side menu on the left and the selected page on the right."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Taskem-all")
        self.resize(900, 600)

        # Add new pages here, as (menu text, page) pairs.
        self.pages = [
            ("Today", TodayPage()),
            ("Tasks", TasksPage()),
            ("Projects", ProjectsPage()),
            ("Kanban", KanbanPage()),
            ("Calendar", CalendarPage()),
            ("Settings", SettingsPage()),
        ]

        self.menu = QListWidget()
        self.menu.setFixedWidth(160)
        self.stack = QStackedWidget()

        for name, page in self.pages:
            self.menu.addItem(name)
            self.stack.addWidget(page)
            page.changed.connect(self.refresh_all)

        self.menu.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.menu.setCurrentRow(0)

        central = QWidget()
        layout = QHBoxLayout(central)
        layout.addWidget(self.menu)
        layout.addWidget(self.stack)
        self.setCentralWidget(central)

    def refresh_all(self) -> None:
        """Reload every page, because one of them changed something."""
        for _, page in self.pages:
            page.refresh()