"""Task application service.

Web/API layers should call this module instead of running pytest directly.
"""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field
from pathlib import Path

from autolab.config.path_manager import ensure_runtime_dirs, get_task_dir
from autolab.launcher.worker_client import start_worker_process


@dataclass(frozen=True)
class CreateTaskCommand:
    test_path: str
    pytest_args: list[str] = field(default_factory=list)
    env: dict[str, str] = field(default_factory=dict)
    timeout: int | None = None
    retry: int = 0


def create_task(command: CreateTaskCommand) -> dict[str, str]:
    """Create a task file and dispatch it to an isolated Worker process."""

    ensure_runtime_dirs()
    task_id = uuid.uuid4().hex
    task_file = _write_task_file(task_id, command)
    process = start_worker_process(task_file)

    return {
        "task_id": task_id,
        "status": "running",
        "pid": str(process.pid),
    }


def _write_task_file(task_id: str, command: CreateTaskCommand) -> Path:
    task = {
        "task_id": task_id,
        "test_path": command.test_path,
        "pytest_args": command.pytest_args,
        "env": command.env,
        "timeout": command.timeout,
        "retry": command.retry,
    }
    task_file = get_task_dir() / f"{task_id}.json"
    task_file.write_text(json.dumps(task, ensure_ascii=False, indent=2), encoding="utf-8")
    return task_file

