"""Standalone Worker entry point.

The Worker must always write a final status file, even when execution fails,
otherwise the Web side can remain in "running" forever.
"""

from __future__ import annotations

import json
import sys
import traceback
from pathlib import Path

from autolab.config.path_manager import ensure_runtime_dirs, get_status_dir
from autolab.core.runner.task_runner import run_task


def main(argv: list[str] | None = None) -> int:
    argv = argv or sys.argv[1:]
    if len(argv) != 1:
        print("Usage: python -m autolab.worker.main <task_file>", file=sys.stderr)
        return 2

    ensure_runtime_dirs()
    task_file = Path(argv[0])

    try:
        task = json.loads(task_file.read_text(encoding="utf-8"))
        result = run_task(task)
        _write_status(task["task_id"], result)
        return int(result.get("returncode", 1))
    except Exception as exc:
        task_id = task_file.stem
        _write_status(
            task_id,
            {
                "task_id": task_id,
                "status": "failed",
                "returncode": 1,
                "stdout": "",
                "stderr": f"{exc}\n{traceback.format_exc()}",
            },
        )
        return 1


def _write_status(task_id: str, status: dict) -> None:
    status_file = get_status_dir() / f"{task_id}.json"
    status_file.write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())

