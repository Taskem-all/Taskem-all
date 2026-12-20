import datetime
from types import SimpleNamespace

from taskem_all import stats

TODAY = datetime.date(2026, 12, 19)
YESTERDAY = TODAY - datetime.timedelta(days=1)
TOMORROW = TODAY + datetime.timedelta(days=1)


def make_task(due_date=None, done=False, priority=2, in_progress=False):
    return SimpleNamespace(due_date=due_date, done=done, priority=priority, in_progress=in_progress)

def test_task_due_yesterday_is_overdue():
    assert stats.is_overdue(make_task(YESTERDAY), TODAY) is True


def test_done_task_is_never_overdue():
    assert stats.is_overdue(make_task(YESTERDAY, done=True), TODAY) is False


def test_task_due_today_is_not_overdue():
    assert stats.is_overdue(make_task(TODAY), TODAY) is False


def test_task_without_due_date_is_not_overdue():
    assert stats.is_overdue(make_task(None), TODAY) is False


def test_due_today_list():
    due = make_task(TODAY)
    tasks = [due, make_task(TOMORROW), make_task(TODAY, done=True), make_task(None)]

    assert stats.due_today(tasks, TODAY) == [due]


def test_overdue_list():
    late = make_task(YESTERDAY)
    tasks = [late, make_task(TODAY), make_task(YESTERDAY, done=True)]

    assert stats.overdue(tasks, TODAY) == [late]


def test_urgent_list():
    high = make_task(priority=3)
    tasks = [high, make_task(priority=2), make_task(priority=3, done=True)]

    assert stats.urgent(tasks) == [high]


def test_progress_counts_done_tasks():
    tasks = [make_task(done=True), make_task(done=False), make_task(done=True)]

    assert stats.progress(tasks) == (2, 3)


def test_progress_of_nothing():
    assert stats.progress([]) == (0, 0)

def test_status_of_new_task_is_todo():
    assert stats.status_of(make_task()) == "todo"


def test_status_of_task_in_progress_is_doing():
    assert stats.status_of(make_task(in_progress=True)) == "doing"


def test_done_wins_over_in_progress():
    assert stats.status_of(make_task(done=True, in_progress=True)) == "done"
