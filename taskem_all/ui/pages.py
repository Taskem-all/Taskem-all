import datetime

import PyQt6.QtCore as QtCore
import PyQt6.QtWidgets as QtWidgets

import taskem_all.logic as logic
import taskem_all.stats as stats
import taskem_all.ui.dialogs as dialogs

p_types = ["Low", "Medium", "High"]
sorts = ["Default", "Due date", "Priority", "Title"]


def describe(task) -> str:
    """Shows a task"""
    
    text = f"[{p_types[task.priority - 1]}] {task.title}"
    
    if task.in_progress and not task.done:
        text +=" (in progress)"
    
    if task.due_date:
        text += f"  (due {task.due_date.isoformat()})"
    
    return text


def sort_tasks(tasks, how: str) -> list:
    """Sorts the tasks according to the "Sort" box"""
    
    if how == "Due date":
        return sorted(tasks, key=lambda t: (t.due_date is None, t.due_date or datetime.date.max))
    elif how == "Priority":
        return sorted(tasks, key=lambda t: -t.priority)
    elif how == "Title":
        return sorted(tasks, key=lambda t: t.title.lower())
    else:
        return list(tasks)


class TasksPage(QtWidgets.QWidget):
    """The page with all the tasks"""
    
    changed = QtCore.pyqtSignal()

    def __init__(self, parent: QtWidgets.QWidget | None = None) -> None:
        """Builds the page: task list, buttons, filter and search"""
        
        super().__init__(parent)

        self.search = QtWidgets.QLineEdit()
        self.search.setPlaceholderText("Search tasks")
        self.project = QtWidgets.QComboBox()
        self.hide_done = QtWidgets.QCheckBox("Hide done")
        self.sort = QtWidgets.QComboBox()
        self.sort.addItems(sorts)
        self.tasks = QtWidgets.QListWidget()

        add = QtWidgets.QPushButton("Add")
        edit = QtWidgets.QPushButton("Edit")
        delete = QtWidgets.QPushButton("Delete")
        start = QtWidgets.QPushButton("Start / Stop")
        add.clicked.connect(self.add_task)
        edit.clicked.connect(self.edit_task)
        delete.clicked.connect(self.delete_task)
        
        start.clicked.connect(self.toggle_in_progress)
        self.tasks.itemDoubleClicked.connect(self.edit_task)
        self.tasks.itemChanged.connect(self.on_checked)

        top = QtWidgets.QHBoxLayout()
        top.addWidget(self.search, 2)
        top.addWidget(self.project, 1)
        top.addWidget(self.sort, 1)
        top.addWidget(self.hide_done)

        bottom = QtWidgets.QHBoxLayout()
        bottom.addWidget(add)
        bottom.addWidget(edit)
        bottom.addWidget(delete)
        bottom.addWidget(start)
        bottom.addStretch()

        layout = QtWidgets.QVBoxLayout(self)
        layout.addLayout(top)
        layout.addWidget(self.tasks)
        layout.addLayout(bottom)

        self.refresh()

        self.search.textChanged.connect(self.show_tasks)
        self.project.currentIndexChanged.connect(self.show_tasks)
        self.sort.currentIndexChanged.connect(self.show_tasks)
        self.hide_done.toggled.connect(self.show_tasks)

    def refresh(self) -> None:
        """Reloads the project filter and task list
        If a project was chosen it stays chosen
        """

        keep = self.project.currentData()
        self.project.blockSignals(True)
        self.project.clear()
        self.project.addItem("All projects", None)
        for p in logic.list_projects():
            self.project.addItem(p.name, p.id)

        index = self.project.findData(keep)
        self.project.setCurrentIndex(max(index, 0))
        self.project.blockSignals(False)

        self.show_tasks()

    def show_tasks(self, *_) -> None:
        """Shows the task matching the user's requirements
        Checks sort condition, search query, "Hide done" and project
        """
        
        tasks = logic.list_tasks(
            search=self.search.text(),
            project_id=self.project.currentData(),
            show_done=not self.hide_done.isChecked(),
        )
        tasks = sort_tasks(tasks, self.sort.currentText())

        self.tasks.blockSignals(True)
        self.tasks.clear()
        for t in tasks:
            item = QtWidgets.QListWidgetItem(describe(t))
            item.setData(QtCore.Qt.ItemDataRole.UserRole, t.id)
            if t.done:
                item.setCheckState(QtCore.Qt.CheckState.Checked)
            else:
                item.setCheckState(QtCore.Qt.CheckState.Unchecked)
            self.tasks.addItem(item)
        
        self.tasks.blockSignals(False)

    def selected_task(self):
        item = self.tasks.currentItem()
        if item is None:
            return None

        task_id = item.data(QtCore.Qt.ItemDataRole.UserRole)
        for t in logic.list_tasks():
            if t.id == task_id:
                return t
        
        return None

    def on_checked(self, item) -> None:
        done = item.checkState() == QtCore.Qt.CheckState.Checked
        logic.set_done(item.data(QtCore.Qt.ItemDataRole.UserRole), done)
        QtCore.QTimer.singleShot(0, self.changed.emit)

    def add_task(self) -> None:
        if dialogs.TaskDialog(parent=self).exec():
            self.changed.emit()

    def edit_task(self, *_) -> None:
        task = self.selected_task()
        if task is not None and dialogs.TaskDialog(task, parent=self).exec():
            self.changed.emit()

    def delete_task(self) -> None:
        task = self.selected_task()
        if task is None:
            return

        answer = QtWidgets.QMessageBox.question(self, "Delete task", f'Delete "{task.title}"?')
        if answer == QtWidgets.QMessageBox.StandardButton.Yes:
            logic.delete_task(task.id)
            self.changed.emit()
            
    def toggle_in_progress(self) -> None:
        task = self.selected_task()
        if task is None or task.done:
            return
 
        logic.set_in_progress(task.id, not task.in_progress)
        self.changed.emit()


class TodayPage(QtWidgets.QWidget):
    """Shows tasks due today, overdue and urgent"""
    changed = QtCore.pyqtSignal()

    def __init__(self, parent: QtWidgets.QWidget | None = None) -> None:
        """Builds the page"""
        
        super().__init__(parent)

        self.sections = {
            "due": (QtWidgets.QLabel(), QtWidgets.QListWidget()),
            "overdue": (QtWidgets.QLabel(), QtWidgets.QListWidget()),
            "urgent": (QtWidgets.QLabel(), QtWidgets.QListWidget()),
        }

        layout = QtWidgets.QVBoxLayout(self)
        for label, tasks in self.sections.values():
            layout.addWidget(label)
            layout.addWidget(tasks)

        self.refresh()

    def refresh(self) -> None:
        """Reload the tasks and rebuild the three lists and their counts"""
        
        tasks = logic.list_tasks()
        groups = {
            "due": ("Due today", stats.due_today(tasks)),
            "overdue": ("Overdue", stats.overdue(tasks)),
            "urgent": ("Urgent", stats.urgent(tasks)),
        }

        for key, (title, found) in groups.items():
            label, listing = self.sections[key]
            label.setText(f"{title} ({len(found)})")
            listing.clear()
            for t in found:
                listing.addItem(describe(t))