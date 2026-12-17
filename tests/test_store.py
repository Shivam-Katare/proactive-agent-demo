import pytest

from tasklite.store import Store


def test_add_assigns_increasing_ids(tmp_path):
    store = Store(tmp_path / "tasks.json")
    assert store.add("one").id == 1
    assert store.add("two").id == 2


def test_rejects_unknown_priority(tmp_path):
    with pytest.raises(ValueError):
        Store(tmp_path / "tasks.json").add("x", priority="urgent")


def test_save_and_load_round_trip(tmp_path):
    path = tmp_path / "tasks.json"
    store = Store(path)
    store.add("write docs", "high", ["docs"])
    store.save()
    loaded = Store(path)
    assert loaded.tasks[0].title == "write docs"
    assert loaded.tasks[0].tags == {"docs"}


def test_pending_sorted_by_priority(tmp_path):
    store = Store(tmp_path / "tasks.json")
    store.add("low one", "low")
    store.add("high one", "high")
    store.add("normal one")
    assert [t.title for t in store.pending()] == ["high one", "normal one", "low one"]


def test_complete_hides_task(tmp_path):
    store = Store(tmp_path / "tasks.json")
    task = store.add("ship it")
    store.complete(task.id)
    assert store.pending() == []


def test_tag_line(tmp_path):
    task = Store(tmp_path / "tasks.json").add("fix login", tags=["bug", "urgent"])
    assert task.tag_line() == "bug, urgent"
