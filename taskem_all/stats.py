import datetime


def is_overdue(task, today: datetime.date | None = None) -> bool:
    """A task is overdue when its due date has passed and it is not done."""
    today = today or datetime.date.today()
    return not task.done and task.due_date is not None and task.due_date < today


def due_today(tasks, today: datetime.date | None = None) -> list:
    today = today or datetime.date.today()
    return [t for t in tasks if not t.done and t.due_date == today]


def overdue(tasks, today: datetime.date | None = None) -> list:
    return [t for t in tasks if is_overdue(t, today)]


def urgent(tasks) -> list:
    """Urgent means the highest priority (3) and not done."""
    return [t for t in tasks if not t.done and t.priority == 3]


def progress(tasks) -> tuple[int, int]:
    """Return (done, total) for a list of tasks."""
    return sum(1 for t in tasks if t.done), len(tasks)

def status_of(task) -> str:
    """Kanban column of a task: "done", "doing" or "todo"."""
    if task.done:
        return "done"
    if task.in_progress:
        return "doing"
    return "todo"