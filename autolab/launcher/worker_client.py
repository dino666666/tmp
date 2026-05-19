"""Worker process launcher used by Server/Application layers."""

from __future__ import annotations

from pathlib import Path
import subprocess
import sys

from autolab.config.path_manager import get_project_root


def start_worker_process(task_file: Path) -> subprocess.Popen:
    """Start Worker in source mode or packaged mode."""

    if getattr(sys, "frozen", False):
        command = [str(get_project_root() / "autolab_worker" / "autolab_worker.exe"), str(task_file)]
    else:
        command = [sys.executable, "-m", "autolab.worker.main", str(task_file)]

    return subprocess.Popen(
        command,
        cwd=get_project_root(),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

