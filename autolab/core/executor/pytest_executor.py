"""Pytest executor used by the Worker process."""

from __future__ import annotations

import os
import subprocess
import sys

from autolab.config.path_manager import get_project_root


def run_pytest(
    test_path: str,
    pytest_args: list[str] | None = None,
    env: dict[str, str] | None = None,
    timeout: int | None = None,
) -> dict:
    """Run pytest in a subprocess and capture its result."""

    pytest_args = pytest_args or []
    process_env = os.environ.copy()
    process_env.update(env or {})

    completed = subprocess.run(
        [sys.executable, "-m", "pytest", test_path, *pytest_args],
        cwd=get_project_root(),
        env=process_env,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )

    return {
        "returncode": completed.returncode,
        "stdout": completed.stdout,
        "stderr": completed.stderr,
    }

