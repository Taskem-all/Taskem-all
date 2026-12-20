import datetime

import sqlalchemy as sa

from taskem_all import database as db
from taskem_all import models

Task = models.Task
Project = models.Project

Editable_Fields = {"title", "notes", "priority", "due_date", "done", "in_progress", "project_id"}


def clean_text(text: str, field: str) -> str:
    """Remove the spaces in a text
    Raises an error if the entry is NULL or nothing remains
    """
    
    text = text.strip()
    
    if not text:
        raise ValueError(f"{field} cannot be empty")
    
    return text

def check_priority(priority: int) -> None:
    if type(priority) is not int or not models.priority_low <= priority <= models.priority_high:
        raise ValueError("Priority must be an integer between 1 and 3")

def check_project(sesh, project_id: int | None) -> None:
    if project_id is not None and sesh.get(Project, project_id) is None:
        raise ValueError("Project does not exist")

def check_flag(value: object, field: str) -> None: 
    if not isinstance(value, bool):
        raise ValueError(f"{field} must be True or False")
    
def check_due_date(due_date: datetime.date | None) -> None:
    is_date = isinstance(due_date, datetime.date) and not isinstance(due_date, datetime.datetime)
    if due_date is not None and not is_date:
        raise ValueError("Due date must be a date")

def add_task(title: str,
    priority: int = models.priority_medium,
    due_date: datetime.date | None = None,
    in_progress: bool = False,
    project_id: int | None = None,
    notes: str = "",
) -> Task:
    """Create a new task and save it in the database
    Raises an error if the inputs are invalid(title, priority, project)
    """
    
    title = clean_text(title, "Title")
    check_priority(priority)
    check_due_date(due_date)
    check_flag(in_progress, "In progress")
    
    with db.session_scope() as sesh:
        check_project(sesh, project_id)
        task = Task(title=title,
            priority=priority,
            due_date=due_date,
            project_id=project_id,
            notes=notes, 
            in_progress=in_progress,           
        )
        
        sesh.add(task)
    
    return task

def update_task(task_id: int, **changes: object) -> Task:
    """Change the fields of an existing task
    Only the passed fields are modified
    Raises an error if the new inputs are invalid or the task does not exist
    """
    
    if set(changes) - Editable_Fields:
        raise ValueError("Invalid fields")
    
    if "title" in changes:
        changes["title"] = clean_text(changes["title"], "Title")
        
    if "priority" in changes:
        check_priority(changes["priority"])
        
    if "due_date" in changes:
        check_due_date(changes["due_date"])
        
    if "done" in changes:
        check_flag(changes["done"], "Done")

    if "in_progress" in changes:
        check_flag(changes["in_progress"], "In progress")
        
    with db.session_scope() as sesh:
        task = sesh.get(Task, task_id)
        
        if task is None:
            raise LookupError("Task does not exist")
        
        check_project(sesh, changes.get("project_id"))
        
        for field, value in changes.items():
            setattr(task, field, value)
    
    return task

def set_done(task_id: int, done: bool) -> None:
    if done:
        update_task(task_id, done=True, in_progress=False)
    else:
        update_task(task_id, done=False)

def set_in_progress(task_id: int, in_progress: bool) -> None:
    update_task(task_id, in_progress=in_progress)
    
def delete_task(task_id: int) -> None:
    """Deletes a task permanently
    Raises an error if the task does not exist
    """
    
    with db.session_scope() as sesh:
        task = sesh.get(Task, task_id)
        if task is None:
            raise LookupError("Task does not exist")
        
        sesh.delete(task)

def list_tasks(
    search: str = "", project_id: int | None = None, show_done: bool = True
) -> list[Task]:
    """Returns the tasks that match a given filter"""
    
    with db.session_scope() as sesh:
        tasks = list(sesh.scalars(sa.select(Task)))
        
    search = search.strip().lower()
    tasks = [t for t in tasks if search in t.title.lower() or search in t.notes.lower()]
    
    if project_id is not None:
        tasks = [t for t in tasks if t.project_id == project_id]
    
    if not show_done:
        tasks = [t for t in tasks if not t.done]
        
    return sorted(tasks, key=lambda t:(t.done, t.due_date or datetime.date.max, -t.priority, t.id))

def add_project(name: str) -> Project:
    """Creates a brand new project
    Raises an error if the name is invalid
    """
    
    name = clean_text(name, "Name")
    
    with db.session_scope() as sesh:
        project = Project(name=name)
        sesh.add(project)
        
    return project

def delete_project(project_id: int) -> None:
    """Deletes a project
    The tasks are not deleted
    Raises an error if the project does not exist
    """
    
    with db.session_scope() as sesh:
        project = sesh.get(Project, project_id)
        if project is None:
            raise LookupError("Project does not exist")
        
        sesh.delete(project)

def list_projects() -> list[Project]:
    """Returns all projects in a sorted order"""
    
    temp = sa.select(Project).order_by(sa.func.lower(Project.name), Project.id)
    with db.session_scope() as sesh:
        return list(sesh.scalars(temp))