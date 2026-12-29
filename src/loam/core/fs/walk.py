from __future__ import annotations

import os
from pathlib import Path

from loam.core.fs.ignore import DEFAULT_IGNORED_DIRS


def iter_files(root: Path, *, max_depth: int | None = None) -> list[Path]:
    """Deterministic bounded file walk, skipping ignored directories."""
    results: list[Path] = []
    root = root.resolve()
    for dirpath, dirnames, filenames in os.walk(root):
        current = Path(dirpath)
        depth = len(current.relative_to(root).parts)
        dirnames[:] = sorted(
            name for name in dirnames if name not in DEFAULT_IGNORED_DIRS
        )
        if max_depth is not None and depth >= max_depth:
            dirnames[:] = []
        for filename in sorted(filenames):
            results.append(current / filename)
    return results


def root_entries(root: Path) -> list[str]:
    try:
        return sorted(entry.name for entry in root.iterdir())
    except OSError:
        return []
