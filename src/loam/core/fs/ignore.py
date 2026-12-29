from __future__ import annotations

DEFAULT_IGNORED_DIRS = frozenset(
    {
        ".git",
        "node_modules",
        ".loam",
        "dist",
        "build",
        "out",
        "target",
        ".next",
        ".nuxt",
        "coverage",
        ".venv",
        "venv",
        "env",
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        "vendor",
        "bin",
        "obj",
        ".idea",
        ".vscode",
        "tmp",
        "temp",
    }
)


def is_ignored(name: str) -> bool:
    return name in DEFAULT_IGNORED_DIRS
