import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import RLock
from typing import Any


DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "tasks.json"
TASKS_LOCK = RLock()


def load_tasks() -> list[dict[str, Any]]:
    """Read all task records from the local JSON data file."""
    with TASKS_LOCK:
        if not DATA_FILE.exists():
            return []

        with DATA_FILE.open("r", encoding="utf-8") as handle:
            return json.load(handle)


def save_tasks(tasks: list[dict[str, Any]]) -> None:
    """Persist task records back to disk."""
    temporary_path = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=DATA_FILE.parent, delete=False
        ) as handle:
            temporary_path = Path(handle.name)
            json.dump(tasks, handle, indent=2)
        temporary_path.replace(DATA_FILE)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def next_task_id(tasks: list[dict[str, Any]]) -> int:
    """Generate the next numeric ID based on the existing records."""
    return max((task["id"] for task in tasks), default=0) + 1
