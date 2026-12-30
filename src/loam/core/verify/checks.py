from __future__ import annotations

import fnmatch
from pathlib import Path, PurePosixPath

from loam.core import layout
from loam.core.config.load import load_checks
from loam.core.config.schema import CheckItem, ChecksConfig
from loam.core.errors import LoamError
from loam.core.paths import foundation_rel

_CHECKS_PATH = foundation_rel(layout.CHECKS_FILE)


def load_checks_validated(root: Path) -> ChecksConfig:
    config = load_checks(root)
    if config.schemaVersion != layout.SCHEMA_VERSION:
        raise LoamError(
            "CONFIG_INVALID",
            f"Unsupported checks.yaml schemaVersion: {config.schemaVersion}",
            hint=f"Use schemaVersion: {layout.SCHEMA_VERSION}.",
            path=_CHECKS_PATH,
        )
    if config.defaults.timeoutMs <= 0:
        raise LoamError(
            "CONFIG_INVALID",
            "checks.yaml defaults.timeoutMs must be a positive integer.",
            hint="Set defaults.timeoutMs to a positive number of milliseconds.",
            path=_CHECKS_PATH,
        )
    seen: set[str] = set()
    for item in config.checks:
        if not item.id.strip():
            raise LoamError(
                "CONFIG_INVALID",
                "checks.yaml contains a check with an empty id.",
                hint="Give every check a unique non-empty id.",
                path=_CHECKS_PATH,
            )
        if item.id in seen:
            raise LoamError(
                "CONFIG_INVALID",
                f"Duplicate check id in checks.yaml: {item.id}",
                hint="Check ids must be unique.",
                path=_CHECKS_PATH,
            )
        seen.add(item.id)
        if item.level not in layout.CHECK_LEVELS:
            raise LoamError(
                "CONFIG_INVALID",
                f"Invalid level for check `{item.id}`: {item.level}",
                hint="Allowed levels: " + ", ".join(layout.CHECK_LEVELS),
                path=_CHECKS_PATH,
            )
        if not item.command.strip():
            raise LoamError(
                "CONFIG_INVALID",
                f"Check `{item.id}` has an empty command.",
                hint="Provide the full shell command to run.",
                path=_CHECKS_PATH,
            )
        if item.timeoutMs is not None and item.timeoutMs <= 0:
            raise LoamError(
                "CONFIG_INVALID",
                f"Check `{item.id}` has a non-positive timeoutMs.",
                hint="Use a positive number of milliseconds or omit timeoutMs.",
                path=_CHECKS_PATH,
            )
    return config


def check_matches_path(path: str, pattern: str) -> bool:
    normalized_path = path.replace("\\", "/").lstrip("./")
    normalized_pattern = pattern.replace("\\", "/").strip()
    if normalized_pattern.startswith("./"):
        normalized_pattern = normalized_pattern[2:]
    if not normalized_pattern:
        return False
    if normalized_pattern.endswith("/"):
        normalized_pattern += "**"
    if fnmatch.fnmatchcase(normalized_path, normalized_pattern):
        return True
    try:
        if PurePosixPath(normalized_path).match(normalized_pattern):
            return True
    except ValueError:
        pass
    if normalized_pattern.endswith("/**"):
        prefix = normalized_pattern[:-3]
        if normalized_path == prefix or normalized_path.startswith(prefix + "/"):
            return True
    return False


def check_in_changed_scope(item: CheckItem, changed: list[str]) -> bool:
    if not item.appliesTo:
        return True
    return any(
        check_matches_path(path, pattern)
        for pattern in item.appliesTo
        for path in changed
    )


def task_check_ids(root: Path, task_id: str) -> tuple[str, list[str]]:
    from loam.core.tasks.store import show_task

    record = show_task(root, task_id)
    raw = record.meta.get("checks") or []
    ids = [str(item) for item in raw] if isinstance(raw, list) else []
    return record.id, ids


def validate_task_check_ids(items: list[CheckItem], ids: list[str]) -> None:
    known = {item.id for item in items}
    for check_id in ids:
        if check_id not in known:
            raise LoamError(
                "CHECK_NOT_FOUND",
                f"Task references unknown check id: {check_id}",
                hint="Available check ids: " + (", ".join(sorted(known)) or "none"),
            )
