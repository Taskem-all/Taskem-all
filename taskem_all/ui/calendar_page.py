import datetime

from PyQt6.QtCore import QDate, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QTextCharFormat
from PyQt6.QtWidgets import QCalendarWidget, QHBoxLayout, QLabel, QListWidget, QVBoxLayout, QWidget

from taskem_all import logic
from taskem_all.ui.forecast import ForecastLoader


class CalendarPage(QWidget):
    changed = pyqtSignal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        self.calendar = QCalendarWidget()
        self.day_label = QLabel()
        self.forecast = QLabel()
        self.tasks = QListWidget()

        self.calendar.selectionChanged.connect(self.show_day)

        right = QVBoxLayout()
        right.addWidget(self.day_label)
        right.addWidget(self.forecast)
        right.addWidget(self.tasks)

        layout = QHBoxLayout(self)
        layout.addWidget(self.calendar, 2)
        layout.addLayout(right, 1)

        self.refresh()

    def selected_day(self) -> datetime.date:
        return self.calendar.selectedDate().toPyDate()

    def refresh(self) -> None:
        """Mark the days that have tasks, then show the selected day."""
        self.calendar.setDateTextFormat(QDate(), QTextCharFormat())

        marked = QTextCharFormat()
        marked.setFontWeight(QFont.Weight.Bold)
        marked.setBackground(QColor("#cfe3ff"))

        for task in logic.list_tasks(show_done=False):
            if task.due_date:
                day = QDate(task.due_date.year, task.due_date.month, task.due_date.day)
                self.calendar.setDateTextFormat(day, marked)

        self.show_day()

    def show_day(self) -> None:
        """Show the tasks of the selected day and ask for its forecast."""
        day = self.selected_day()
        self.day_label.setText(day.strftime("%A, %d %B %Y"))

        self.tasks.clear()
        for task in logic.list_tasks():
            if task.due_date == day:
                mark = "[x]" if task.done else "[ ]"
                self.tasks.addItem(f"{mark} {task.title}")

        if self.tasks.count() == 0:
            self.tasks.addItem("No tasks due this day")

        self.forecast.clear()
        loader = ForecastLoader(day)
        loader.signals.loaded.connect(self.show_forecast)
        loader.start()

    def show_forecast(self, day, text: str) -> None:
        # Ignore an answer that arrives after the user picked another day.
        if day == self.selected_day():
            self.forecast.setText(f"Forecast: {text}" if text else "")