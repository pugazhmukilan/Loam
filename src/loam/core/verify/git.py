from __future__ import annotations

import subprocess
from pathlib import Path

from loam.core.errors import LoamError


def _git(root: Path, args: list[str]) -> str:
    try:
        completed = subprocess.run(
            ["git", *args],
            cwd=root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except OSError as exc:
        raise LoamError(
            "GIT_UNAVAILABLE",
            f"Could not run git: {exc}",
            hint="Install git or omit --changed/--base.",
        ) from exc
    if completed.returncode != 0:
        message = completed.stderr.strip() or completed.stdout.strip() or "git command failed"
        raise LoamError(
            "GIT_ERROR",
            message,
            hint="Ensure this is a git repository and the base revision exists.",
        )
    return completed.stdout


def _lines(output: str) -> list[str]:
    return [line.strip() for line in output.splitlines() if line.strip()]


def changed_files(root: Path, base: str | None = None) -> list[str]:
    if not (root / ".git").exists():
        raise LoamError(
            "NOT_GIT_REPOSITORY",
            "Changed-file selection requires a git repository.",
            hint="Run verification without --changed/--base, or initialize git first.",
        )
    files: set[str] = set()
    if base is not None:
        files.update(_lines(_git(root, ["diff", "--name-only", base])))
    else:
        files.update(_lines(_git(root, ["diff", "--name-only"])))
        files.update(_lines(_git(root, ["diff", "--cached", "--name-only"])))
    files.update(_lines(_git(root, ["ls-files", "--others", "--exclude-standard"])))
    return sorted(path.replace("\\", "/") for path in files)
