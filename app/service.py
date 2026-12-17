from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from .store import TASKS_LOCK, load_tasks, next_task_id, save_tasks


def list_tasks(status: str | None = None, q: str | None = None) -> list[dict[str, Any]]:
    """Return task records, optionally filtered by status and search text."""
    tasks = load_tasks()
    keyword = q.casefold() if q else None
    filtered: list[dict[str, Any]] = []

    for task in tasks:
        if status and task["status"] != status:
            continue

        if keyword and not any(
            keyword in task[field].casefold() for field in ("title", "description")
        ):
            continue

        filtered.append(task)

    return filtered


def get_task(task_id: int) -> dict[str, Any] | None:
    """Find a single task by ID."""
    tasks = load_tasks()
    return next((task for task in tasks if task["id"] == task_id), None)


def create_task(payload: dict[str, Any]) -> dict[str, Any]:
    """Create a new task and persist it."""
    with TASKS_LOCK:
        tasks = load_tasks()
        task = {
            "id": next_task_id(tasks),
            "title": payload["title"],
            "description": payload["description"],
            "status": "open",
            "priority": payload["priority"],
            "created_at": datetime.now(timezone.utc).isoformat(),
            "completed_at": None,
        }
        tasks.append(task)
        save_tasks(tasks)
        return task


def complete_task(task_id: int) -> dict[str, Any] | None:
    """Mark a task as completed."""
    with TASKS_LOCK:
        tasks = load_tasks()
        task = next((task for task in tasks if task["id"] == task_id), None)
        if task is None or (task["status"] == "done" and task.get("completed_at")):
            return task

        task["status"] = "done"
        task["completed_at"] = datetime.now(timezone.utc).isoformat()
        save_tasks(tasks)
        return task
