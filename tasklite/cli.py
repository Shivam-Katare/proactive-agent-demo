"""tasklite command line."""

from __future__ import annotations

import argparse
import json
import sys

from .store import PRIORITIES, Store


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="tasklite", description="A tiny task list for your terminal.")
    parser.add_argument("--file", help="task file to use (default: $TASKLITE_FILE or ~/.tasklite.json)")
    parser.add_argument("--version", action="version", version="tasklite 0.1.0")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="add a task")
    add.add_argument("title")
    add.add_argument("--priority", choices=PRIORITIES, default="normal")
    add.add_argument("--tag", action="append", default=[], help="tag the task (repeatable)")

    ls = sub.add_parser("list", help="list pending tasks")
    ls.add_argument("--format", choices=("table", "json"), default="table")
    ls.add_argument("--tag", help="only tasks with this tag")

    done = sub.add_parser("done", help="mark a task as done")
    done.add_argument("id", type=int)

    args = parser.parse_args(argv)
    store = Store(args.file)

    if args.command == "add":
        task = store.add(args.title, args.priority, args.tag)
        store.save()
        print(f"Added #{task.id}: {task.title}")
    elif args.command == "list":
        tasks = [t for t in store.pending() if not args.tag or args.tag in t.tags]
        if args.format == "json":
            print(json.dumps([{"id": t.id, "title": t.title, "priority": t.priority, "tags": sorted(t.tags)}
                              for t in tasks], indent=2))
        else:
            for t in tasks:
                tags = f"  [{t.tag_line()}]" if t.tags else ""
                print(f"#{t.id:<3} {t.priority:<6} {t.title}{tags}")
    elif args.command == "done":
        try:
            task = store.complete(args.id)
        except KeyError as exc:
            print(exc.args[0], file=sys.stderr)
            return 1
        store.save()
        print(f"Done #{task.id}: {task.title}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
