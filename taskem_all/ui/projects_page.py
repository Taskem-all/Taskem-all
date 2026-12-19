from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from taskem_all import logic, stats

INBOX = None  # the project_id of tasks that have no project


class ProjectsPage(QWidget):
    changed = pyqtSignal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        self.projects = QListWidget()
        self.summary = QLabel()
        self.bar = QProgressBar()
        self.tasks = QListWidget()

        add = QPushButton("Add project")
        self.delete = QPushButton("Delete project")
        add.clicked.connect(self.add_project)
        self.delete.clicked.connect(self.delete_project)
        self.projects.currentItemChanged.connect(self.show_selected)

        buttons = QHBoxLayout()
        buttons.addWidget(add)
        buttons.addWidget(self.delete)

        left = QVBoxLayout()
        left.addWidget(QLabel("Projects"))
        left.addWidget(self.projects)
        left.addLayout(buttons)

        right = QVBoxLayout()
        right.addWidget(self.summary)
        right.addWidget(self.bar)
        right.addWidget(self.tasks)

        layout = QHBoxLayout(self)
        layout.addLayout(left, 1)
        layout.addLayout(right, 2)

        self.refresh()

    def tasks_of(self, project_id: int | None) -> list:
        """The tasks of one project, or the Inbox tasks when project_id is None."""
        if project_id is INBOX:
            return [t for t in logic.list_tasks() if t.project_id is None]
        return logic.list_tasks(project_id=project_id)

    def selected_id(self) -> int | None:
        item = self.projects.currentItem()
        return item.data(Qt.ItemDataRole.UserRole) if item else INBOX

    def refresh(self) -> None:
        """Rebuild the list of projects and keep the selection."""
        keep = self.selected_id()
        self.projects.blockSignals(True)
        self.projects.clear()

        entries = [(INBOX, "Inbox")]
        entries += [(p.id, p.name) for p in logic.list_projects()]

        for project_id, name in entries:
            done, total = stats.progress(self.tasks_of(project_id))
            item = QListWidgetItem(f"{name}  ({done}/{total})")
            item.setData(Qt.ItemDataRole.UserRole, project_id)
            self.projects.addItem(item)
            if project_id == keep:
                self.projects.setCurrentItem(item)

        if self.projects.currentItem() is None:
            self.projects.setCurrentRow(0)

        self.projects.blockSignals(False)
        self.show_selected()

    def show_selected(self, *_) -> None:
        """Show the progress and the tasks of the selected project."""
        project_id = self.selected_id()
        tasks = self.tasks_of(project_id)
        done, total = stats.progress(tasks)

        self.summary.setText(f"{done} of {total} tasks done")
        self.bar.setMaximum(max(total, 1))
        self.bar.setValue(done)
        self.delete.setEnabled(project_id is not INBOX)

        self.tasks.clear()
        for task in tasks:
            mark = "[x]" if task.done else "[ ]"
            self.tasks.addItem(f"{mark} {task.title}")

    def add_project(self) -> None:
        name, ok = QInputDialog.getText(self, "Add project", "Project name:")
        if not ok:
            return

        try:
            logic.add_project(name)
        except ValueError as error:
            QMessageBox.warning(self, "Add project", str(error))
            return

        self.changed.emit()

    def delete_project(self) -> None:
        project_id = self.selected_id()
        if project_id is INBOX:
            return

        count = len(self.tasks_of(project_id))
        if count:
            box = QMessageBox(self)
            box.setWindowTitle("Delete project")
            box.setText(f"This project has {count} tasks. What should happen to them?")
            move = box.addButton("Move to Inbox", QMessageBox.ButtonRole.AcceptRole)
            remove = box.addButton("Delete them", QMessageBox.ButtonRole.DestructiveRole)
            box.addButton(QMessageBox.StandardButton.Cancel)
            box.exec()

            if box.clickedButton() is remove:
                for task in self.tasks_of(project_id):
                    logic.delete_task(task.id)
            elif box.clickedButton() is not move:
                return

        logic.delete_project(project_id)
        self.changed.emit()