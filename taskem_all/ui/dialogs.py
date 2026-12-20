import PyQt6.QtCore as QtCore
import PyQt6.QtWidgets as QtWidgets

import taskem_all.logic as logic

p_types = ["Low", "Medium", "High"]


class TaskDialog(QtWidgets.QDialog):
    """Displays a form for adding a new task or editing an existing one"""
    
    def __init__(self, task=None, parent=None) -> None:
        """Builds the form"""
        
        super().__init__(parent)
        self.task = task

        if task is None:
            self.setWindowTitle("Add task")
        else:
            self.setWindowTitle("Edit task")

        self.title = QtWidgets.QLineEdit()
        self.notes = QtWidgets.QPlainTextEdit()

        self.priority = QtWidgets.QComboBox()
        self.priority.addItems(p_types)
        self.priority.setCurrentIndex(1)

        self.due = QtWidgets.QCheckBox("Has a due date")
        self.due_edit = QtWidgets.QDateEdit(QtCore.QDate.currentDate())
        self.due_edit.setCalendarPopup(True)
        self.due_edit.setEnabled(False)
        self.due.toggled.connect(self.due_edit.setEnabled)

        self.project = QtWidgets.QComboBox()
        self.project.addItem("Inbox", None)
        for p in logic.list_projects():
            self.project.addItem(p.name, p.id)
            
        self.in_progress = QtWidgets.QCheckBox("In progress")

        form_layout = QtWidgets.QFormLayout(self)
        form_layout.addRow("Title", self.title)
        form_layout.addRow("Notes", self.notes)
        form_layout.addRow("Priority", self.priority)
        form_layout.addRow(self.due, self.due_edit)
        form_layout.addRow("Project", self.project)
        form_layout.addRow(self.in_progress)

        save = QtWidgets.QPushButton("Save")
        cancel = QtWidgets.QPushButton("Cancel")
        save.clicked.connect(self.save)
        cancel.clicked.connect(self.reject)
        form_layout.addRow(save, cancel)

        if task is not None:
            self.get_values(task)

    def get_values(self, task) -> None:
        """Fill the form with the values of an existing task"""
        
        self.title.setText(task.title)
        self.notes.setPlainText(task.notes)
        self.priority.setCurrentIndex(task.priority - 1)

        if task.due_date is not None:
            self.due.setChecked(True)
            self.due_edit.setDate(task.due_date)

        self.project.setCurrentIndex(self.project.findData(task.project_id))
        
        self.in_progress.setChecked(task.in_progress and not task.done)
        self.in_progress.setEnabled(not task.done)

    def save(self) -> None:
        """Reads the from
        If there was a logical error it shows a warning and waits for the user to fix
        If everything is alright it adds the task/updates an existing one and closes the window
        """
        
        due_date = None
        if self.due.isChecked():
            due_date = self.due_edit.date().toPyDate()

        is_done = self.task is not None and self.task.done

        fields = {
            "title": self.title.text(),
            "notes": self.notes.toPlainText(),
            "priority": self.priority.currentIndex() + 1,
            "due_date": due_date,
            "project_id": self.project.currentData(),
            "in_progress": self.in_progress.isChecked() and not is_done,
        }

        try:
            if self.task is None:
                logic.add_task(**fields)
            else:
                logic.update_task(self.task.id, **fields)

        except (ValueError, LookupError) as err:
            QtWidgets.QMessageBox.warning(self, "Task", str(err))
            return

        self.accept()