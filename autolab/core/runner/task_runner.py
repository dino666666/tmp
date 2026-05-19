"""Task runner for Worker-side execution orchestration."""

from __future__ import annotations

from autolab.core.executor.pytest_executor import run_pytest


def run_task(task: dict) -> dict:
    """Run one task payload created by application/task/service."""

    test_path = task["test_path"]
    pytest_args = task.get("pytest_args", [])
    env = task.get("env", {})
    timeout = task.get("timeout")

    result = run_pytest(
        test_path=test_path,
        pytest_args=pytest_args,
        env=env,
        timeout=timeout,
    )

    return {
        "task_id": task["task_id"],
        "status": "finished" if result["returncode"] == 0 else "failed",
        **result,
    }

