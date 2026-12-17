"""Task storage: a single JSON file."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path

DEFAULT_FILE = Path.home() / ".tasklite.json"
PRIORITIES = ("low", "normal", "high")


def store_path() -> Path:
    return Path(os.getenv("TASKLITE_PATH", DEFAULT_FILE))


@dataclass
class Task:
    id: int
    title: str
    priority: str = "normal"
    tags: set[str] = field(default_factory=set)
    done: bool = False

    def tag_line(self) -> str:
        return ", ".join(self.tags)


class Store:
    def __init__(self, path: Path | None = None):
        self.path = Path(path) if path else store_path()
        self.tasks: list[Task] = []
        if self.path.exists():
            for raw in json.loads(self.path.read_text(encoding="utf-8")):
                raw["tags"] = set(raw.get("tags", []))
                self.tasks.append(Task(**raw))

    def save(self) -> None:
        data = [{**asdict(t), "tags": list(t.tags)} for t in self.tasks]
        self.path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def add(self, title: str, priority: str = "normal", tags: list[str] | None = None) -> Task:
        if priority not in PRIORITIES:
            raise ValueError(f"priority must be one of {PRIORITIES}")
        task = Task(id=max((t.id for t in self.tasks), default=0) + 1, title=title,
                    priority=priority, tags=set(tags or []))
        self.tasks.append(task)
        return task

    def complete(self, task_id: int) -> Task:
        for task in self.tasks:
            if task.id == task_id:
                task.done = True
                return task
        raise KeyError(f"no task with id {task_id}")

    def pending(self) -> list[Task]:
        order = {p: i for i, p in enumerate(reversed(PRIORITIES))}
        return sorted((t for t in self.tasks if not t.done), key=lambda t: (order[t.priority], t.id))
