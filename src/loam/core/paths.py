from __future__ import annotations

from pathlib import Path

from loam.core import layout
from loam.core.errors import LoamError


def loam_dir(root: Path) -> Path:
    return root / layout.FOUNDATION_DIR


def foundation_file(root: Path) -> Path:
    return loam_dir(root) / layout.FOUNDATION_FILE


def foundation_path(root: Path, relative: str) -> Path:
    return loam_dir(root) / relative


def foundation_rel(relative: str) -> str:
    if relative in ("", "."):
        return layout.FOUNDATION_DIR
    return f"{layout.FOUNDATION_DIR}/{relative}"


def find_project_root(start: Path) -> Path | None:
    current = start.resolve()
    if current.is_file():
        current = current.parent
    for candidate in (current, *current.parents):
        if (candidate / layout.FOUNDATION_DIR / layout.FOUNDATION_FILE).is_file():
            return candidate
    return None


def require_project_root(start: Path) -> Path:
    found = find_project_root(start)
    if found is None:
        raise LoamError(
            "NOT_INITIALIZED",
            f"No LOAM foundation found starting from {start}",
            hint="Run `loam init` at the project root first.",
        )
    return found


def to_posix(path: Path) -> str:
    return path.as_posix()


def is_within(base: Path, target: Path) -> bool:
    try:
        target.resolve().relative_to(base.resolve())
    except ValueError:
        return False
    return True
