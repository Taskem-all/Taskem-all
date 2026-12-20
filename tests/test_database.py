import datetime
import pathlib
import sys

import pytest
import sqlalchemy as sa

import taskem_all.database as db
from taskem_all import models

Project = models.Project
Task = models.Task

pytestmark = pytest.mark.usefixtures("fresh_db")


def test_tables_are_created():
    with db.session_scope() as session:
        inspect = sa.inspect(session.get_bind())
        tables = inspect.get_table_names()

    assert "projects" in tables
    assert "tasks" in tables


def test_task_defaults_and_readable_after_session_closed():
    with db.session_scope() as sesh:
        task = Task(title="Homework", due_date=datetime.date(2026, 12, 25))
        sesh.add(task)

    assert task.id is not None
    assert task.title == "Homework"
    assert task.notes == ""
    assert task.priority == models.priority_medium
    assert task.done is False
    assert task.project_id is None
    assert task.due_date == datetime.date(2026, 12, 25)


def test_rollback_on_error():
    with pytest.raises(ValueError), db.session_scope() as sesh:
        sesh.add(Project(name="Will not be saved"))
        raise ValueError("Wrong")

    count = sa.select(sa.func.count()).select_from(Project)
    with db.session_scope() as sesh:
        assert sesh.scalar(count) == 0


def test_deleting_project_keeps_its_tasks():
    with db.session_scope() as sesh:
        project = Project(name="Uni")
        sesh.add(project)
        sesh.flush()
        task = Task(title="Lab 3", project_id=project.id)
        sesh.add(task)
        sesh.flush()
        project_id = project.id
        task_id = task.id

    with db.session_scope() as sesh:
        sesh.delete(sesh.get(Project, project_id))

    with db.session_scope() as sesh:
        task = sesh.get(Task, task_id)

        assert task is not None
        assert task.project_id is None


def test_task_cannot_point_to_missing_project():
    with pytest.raises(sa.exc.IntegrityError), db.session_scope() as sesh:
        sesh.add(Task(title="Orphan", project_id=999))


def test_file_database_creates_missing_folder(tmp_path):
    path = tmp_path / "nested" / "taskem.db"
    db.init_db(path)

    assert path.exists()
    
def test_priority_rejection():
    for wrong in (0, 4):
        with pytest.raises(sa.exc.IntegrityError), db.session_scope() as sesh:
            sesh.add(Task(title="Wrong", priority=wrong))
            
def test_not_frozen(monkeypatch):
    monkeypatch.delattr(sys, "frozen", raising=False)
 
    expected = pathlib.Path(db.__file__).resolve().parent.parent
    assert db.get_base_dir() == expected
    
def test_frozen(monkeypatch, tmp_path):
    exe = tmp_path / "dist" / "taskem-all.exe"
    
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(exe))
    
    assert db.get_base_dir() == exe.resolve().parent
 