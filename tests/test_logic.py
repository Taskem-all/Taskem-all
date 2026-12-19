import datetime

import pytest

from taskem_all import logic

pytestmark = pytest.mark.usefixtures("fresh_db")


def titles(tasks: list) -> list[str]:
    return [task.title for task in tasks]


def test_empty_title_is_rejected() -> None:
    with pytest.raises(ValueError):
        logic.add_task("  ")


def test_title_is_trimmed() -> None:
    task = logic.add_task("  buy milk ")
    
    assert task.title == "buy milk"


def test_deleting_project_keeps_tasks() -> None:
    project = logic.add_project("Uni")
    task = logic.add_task("essay", project_id=project.id)
    
    logic.delete_project(project.id)
    
    assert logic.list_tasks()[0].id == task.id
    assert logic.list_tasks()[0].project_id is None


def test_invalid_priority_and_missing_project() -> None:
    with pytest.raises(ValueError):
        logic.add_task("homework", priority=5)
    
    with pytest.raises(ValueError):
        logic.add_task("test", project_id=999)


def test_update() -> None:
    task = logic.add_task("exam")
    updated = logic.update_task(task.id, title="presentation", priority=3)
    
    assert updated.title == "presentation"
    assert updated.priority == 3


def test_delete_done_task() -> None:
    task = logic.add_task("app")
    logic.set_done(task.id, True)
    assert logic.list_tasks()[0].done is True
    
    logic.delete_task(task.id)
    assert logic.list_tasks() == []


def test_tasks_sort() -> None:
    time = datetime.date(2026, 12, 20)
    
    done = logic.add_task("done")
    logic.set_done(done.id, True)
    
    logic.add_task("unspecified date", priority=3)
    logic.add_task("same time lower", priority=1, due_date=time)
    logic.add_task("same time higher", priority=3, due_date=time)
    
    assert titles(logic.list_tasks()) == [
        "same time higher",
        "same time lower",
        "unspecified date",
        "done"
    ]


def test_projects_are_trimmed_and_sorted() -> None:
    logic.add_project("  work ")
    logic.add_project("Art")
    
    with pytest.raises(ValueError):
        logic.add_project("  ")

    assert [project.name for project in logic.list_projects()] == ["Art", "work"]