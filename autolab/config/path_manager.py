"""Centralized path helpers for source and packaged runtime."""

from pathlib import Path
import sys


def get_project_root() -> Path:
    """Return root path for both source mode and PyInstaller onedir mode."""

    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent

    return Path(__file__).resolve().parents[2]


def get_runtime_dir() -> Path:
    return get_project_root() / "runtime"


def get_task_dir() -> Path:
    return get_runtime_dir() / "tasks"


def get_status_dir() -> Path:
    return get_runtime_dir() / "status"


def ensure_runtime_dirs() -> None:
    for path in [get_task_dir(), get_status_dir()]:
        path.mkdir(parents=True, exist_ok=True)

