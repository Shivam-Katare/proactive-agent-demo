# tasklite

A tiny task list for your terminal. Tasks are stored in one JSON file.

## Install

```bash
pip install -e .
```

## Quick start

tasklite add "My first task"
tasklite list

## Usage

```bash
tasklite add "Review the login PR" --priority high --tag work
tasklite add "Buy milk" --tag home
tasklite list
tasklite list --tag work
tasklite list --format json
tasklite done 1
```

### Commands

| Command | Description |
|---|---|
| `add <title>` | Add a task. `--priority low\|normal\|high` (default `normal`), `--tag <name>` (repeatable) |
| `list` | Show pending tasks, highest priority first. `--format table\|json` (default `table`), `--tag <name>` to filter |
| `done <id>` | Mark a task as done |

### Where tasks are stored

By default tasks go to `~/.tasklite.json`. To use another file, set `TASKLITE_FILE` or pass `--file`:

```bash
export TASKLITE_FILE=./work-tasks.json
tasklite --file ./other.json list
```

## Development

```bash
pip install -e . pytest
pytest
```
