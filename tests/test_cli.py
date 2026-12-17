import json

from tasklite.cli import main


def test_add_and_list_json(tmp_path, capsys):
    path = str(tmp_path / "tasks.json")
    assert main(["--file", path, "add", "review PR", "--priority", "high", "--tag", "work"]) == 0
    capsys.readouterr()
    assert main(["--file", path, "list", "--format", "json"]) == 0
    tasks = json.loads(capsys.readouterr().out)
    assert tasks == [{"id": 1, "title": "review PR", "priority": "high", "tags": ["work"]}]


def test_list_filters_by_tag(tmp_path, capsys):
    path = str(tmp_path / "tasks.json")
    main(["--file", path, "add", "a", "--tag", "home"])
    main(["--file", path, "add", "b", "--tag", "work"])
    capsys.readouterr()
    main(["--file", path, "list", "--tag", "work"])
    out = capsys.readouterr().out
    assert "b" in out and " a" not in out


def test_done_unknown_id_fails(tmp_path, capsys):
    assert main(["--file", str(tmp_path / "tasks.json"), "done", "99"]) == 1


def test_env_var_sets_file(tmp_path, monkeypatch, capsys):
    path = tmp_path / "from-env.json"
    monkeypatch.setenv("TASKLITE_FILE", str(path))
    main(["add", "from env"])
    assert path.exists()
