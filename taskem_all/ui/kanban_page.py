from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QVBoxLayout,
    QWidget,
)

from taskem_all import logic, stats
from taskem_all.ui.pages import describe

# (status, column title), left to right.
COLUMNS = [("todo", "To do"), ("doing", "In progress"), ("done", "Done")]


class Column(QListWidget):
    """A list that accepts tasks dragged from the other columns."""

    dropped = pyqtSignal(str)

    def __init__(self, status: str) -> None:
        super().__init__()
        self.status = status
        self.setDragDropMode(QAbstractItemView.DragDropMode.DragDrop)
        self.setDefaultDropAction(Qt.DropAction.MoveAction)

    def dropEvent(self, event) -> None:
        super().dropEvent(event)
        # Tell the page only after Qt has finished the drop.
        QTimer.singleShot(0, lambda: self.dropped.emit(self.status))


class KanbanPage(QWidget):
    """Three columns (To do, In progress, Done). Drag a task to change its status."""

    changed = pyqtSignal()

    def __init__(self) -> None:
        super().__init__()
        self.labels = {}
        self.columns = {}

        layout = QHBoxLayout(self)
        for status, title in COLUMNS:
            label = QLabel(title)
            column = Column(status)
            column.dropped.connect(self.save_column)
            self.labels[status] = label
            self.columns[status] = column

            box = QVBoxLayout()
            box.addWidget(label)
            box.addWidget(column)
            layout.addLayout(box)

        self.refresh()

    def refresh(self) -> None:
        tasks = logic.list_tasks()
        for status, title in COLUMNS:
            found = [t for t in tasks if stats.status_of(t) == status]
            self.labels[status].setText(f"{title} ({len(found)})")

            column = self.columns[status]
            column.clear()
            for task in found:
                text = describe(task)
                if stats.is_overdue(task):
                    text += " (overdue)"
                item = QListWidgetItem(text)
                item.setData(Qt.ItemDataRole.UserRole, task.id)
                column.addItem(item)

    def save_column(self, status: str) -> None:
        """Give every task in this column its status, then tell the other pages."""
        column = self.columns[status]
        tasks = {t.id: t for t in logic.list_tasks()}

        for row in range(column.count()):
            task_id = column.item(row).data(Qt.ItemDataRole.UserRole)
            if stats.status_of(tasks[task_id]) != status:
                logic.update_task(task_id, done=(status == "done"), in_progress=(status == "doing"))

        self.changed.emit()