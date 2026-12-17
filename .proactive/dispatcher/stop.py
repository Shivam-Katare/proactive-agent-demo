"""Graceful stop: what happens when the job is cancelled or runs out of time.

GitHub Actions stops a job by sending SIGINT, then SIGTERM, then killing it a few seconds later.
The handler here never raises in the middle of whatever line happens to be running (that used to
crash the record save half-way). It only:

1. remembers that a stop was requested,
2. kills the running OpenCode process tree, if any (registered with `set_child`),

and the normal code paths take it from there: the current routine is recorded as failed, its
record is still saved (network calls switch to short timeouts), and no further routine starts.

Locally, pressing Ctrl+C a second time quits immediately.
"""

from __future__ import annotations

import os
import signal
import subprocess
import sys

_state: dict = {"signal": None, "child": None}


def requested() -> int | None:
    """The signal number that asked us to stop, or None."""
    return _state["signal"]


def message() -> str:
    sig = _state["signal"]
    name = signal.Signals(sig).name if sig else "signal"
    return f"Stopped from outside by {name} (the job was cancelled or ran out of time)"


def kill_tree(proc: subprocess.Popen) -> None:
    try:
        if os.name == "posix":
            os.killpg(proc.pid, signal.SIGKILL)
        else:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
    except (ProcessLookupError, PermissionError, OSError):
        pass


def kill_leftovers() -> None:
    """In GitHub Actions, kill any OpenCode process still running, e.g. a background server it started
    in its own process group. Only on the CI runner, never on your machine."""
    if os.name == "posix" and os.getenv("GITHUB_ACTIONS") == "true":
        try:
            subprocess.run(["pkill", "-9", "-f", "opencode"], capture_output=True, timeout=10)
        except (subprocess.SubprocessError, OSError):
            pass


def set_child(proc: subprocess.Popen | None) -> None:
    """Register the running agent process. If a stop already came in, kill it right away."""
    _state["child"] = proc
    if proc is not None and _state["signal"] is not None and proc.poll() is None:
        kill_tree(proc)


def network_timeout(normal: float = 120) -> float:
    """Timeout for git/gh network calls: normal, or short once we're stopping (the runner kills us soon)."""
    return 8 if _state["signal"] is not None else normal


def _note(text: str) -> None:
    try:  # os.write is safe inside a signal handler; print() can fail if the main thread is printing
        os.write(sys.stderr.fileno(), text.encode("utf-8", "replace"))
    except (OSError, ValueError, AttributeError):
        pass


def _handler(signum, _frame):
    if _state["signal"] is not None and signum == getattr(signal, "SIGINT", None) and not os.getenv("GITHUB_ACTIONS"):
        raise KeyboardInterrupt  # second Ctrl+C on a local run: quit now
    first = _state["signal"] is None
    _state["signal"] = _state["signal"] or signum
    child = _state["child"]
    if child is not None and child.poll() is None:
        kill_tree(child)
    kill_leftovers()
    if first:
        _note(f"\n{message()}. Finishing up: recording this run and starting no new routines.\n")


def install() -> None:
    for name in ("SIGTERM", "SIGINT"):
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), _handler)
