from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from loam.core import layout
from loam.core.clock import Clock
from loam.core.config.load import load_foundation
from loam.core.config.schema import FoundationConfig
from loam.core.errors import FrontmatterError, LoamError
from loam.core.fs.safe_write import atomic_write_text, exclusive_write_text, read_text_exact
from loam.core.markdown.frontmatter import parse_document, update_frontmatter
from loam.core.markdown.sections import (
    append_to_section,
    replace_section,
    section_has_content,
)
from loam.core.paths import foundation_path, foundation_rel


@dataclass
class TaskRecord:
    path: Path
    relative_path: str
    meta: dict[str, Any]
    body: str
    text: str
    extra: dict[str, Any] = field(default_factory=dict)

    @property
    def id(self) -> str:
        value = self.meta.get("id")
        return str(value) if value is not None else self.path.stem

    @property
    def title(self) -> str:
        return str(self.meta.get("title", ""))

    @property
    def status(self) -> str:
        return str(self.meta.get("status", ""))

    @property
    def priority(self) -> str:
        return str(self.meta.get("priority", ""))

    @property
    def features(self) -> list[str]:
        raw = self.meta.get("features") or []
        return [str(item) for item in raw] if isinstance(raw, list) else []

    @property
    def depends_on(self) -> list[str]:
        raw = self.meta.get("dependsOn") or []
        return [str(item) for item in raw] if isinstance(raw, list) else []


def _task_dir(root: Path, name: str) -> Path:
    return foundation_path(root, f"{layout.TASKS_DIR}/{name}")


def _iter_task_paths(root: Path) -> list[Path]:
    paths: list[Path] = []
    for name in layout.TASK_DIRS:
        directory = _task_dir(root, name)
        if not directory.is_dir():
            continue
        for path in sorted(directory.glob("*.md")):
            if not path.is_file():
                continue
            if path.name.startswith(("_", ".")):
                continue
            paths.append(path)
    return paths


def _record_from_path(root: Path, path: Path) -> TaskRecord:
    text = read_text_exact(path)
    doc = parse_document(text)
    return TaskRecord(
        path=path,
        relative_path=path.relative_to(root).as_posix(),
        meta=dict(doc.meta),
        body=doc.body,
        text=text,
    )


def iter_tasks(root: Path, *, skip_invalid: bool = True) -> list[TaskRecord]:
    records: list[TaskRecord] = []
    for path in _iter_task_paths(root):
        try:
            records.append(_record_from_path(root, path))
        except FrontmatterError:
            if not skip_invalid:
                raise
    return records


def _find_task(root: Path, task_id: str) -> TaskRecord:
    wanted = task_id.strip().lower()
    for path in _iter_task_paths(root):
        try:
            record = _record_from_path(root, path)
        except FrontmatterError:
            continue
        if record.id.lower() == wanted or path.stem.lower() == wanted:
            return record
    raise LoamError(
        "TASK_NOT_FOUND",
        f"Task not found: {task_id}",
        hint="Run `loam task list` to see existing task IDs.",
    )


def next_task_id(root: Path, foundation: FoundationConfig | None = None) -> str:
    config = foundation or load_foundation(root)
    prefix = config.settings.task.idPrefix
    padding = config.settings.task.idPadding
    pattern = re.compile(rf"^{re.escape(prefix)}-(\d+)$", re.IGNORECASE)
    highest = 0
    for path in _iter_task_paths(root):
        match = pattern.match(path.stem)
        if match:
            highest = max(highest, int(match.group(1)))
        try:
            record = _record_from_path(root, path)
        except FrontmatterError:
            continue
        match = pattern.match(str(record.meta.get("id", "")))
        if match:
            highest = max(highest, int(match.group(1)))
    return f"{prefix}-{highest + 1:0{padding}d}"


def read_feature_ids(root: Path, foundation: FoundationConfig | None = None) -> set[str]:
    from loam.core.check.validators.features import feature_index_entries

    config = foundation or load_foundation(root)
    return {entry.id.upper() for entry in feature_index_entries(root, config)}


def _validate_status(status: str, *, allowed: tuple[str, ...]) -> None:
    if status not in allowed:
        raise LoamError(
            "TASK_STATUS_INVALID",
            f"Invalid task status: {status}",
            hint=f"Use one of: {', '.join(allowed)}.",
        )


def _validate_priority(priority: str) -> None:
    if priority not in layout.TASK_PRIORITIES:
        raise LoamError(
            "TASK_PRIORITY_INVALID",
            f"Invalid task priority: {priority}",
            hint=f"Use one of: {', '.join(layout.TASK_PRIORITIES)}.",
        )


def _render_task_document(meta: dict[str, Any], body: str) -> str:
    from loam.core.init.renderers import assemble_document

    return assemble_document(meta, body)


def _template_path(root: Path, name: str) -> Path:
    filename = "task-light.md" if name == "light" else "task-default.md"
    return foundation_path(root, f"{layout.TASK_TEMPLATES_DIR}/{filename}")


_CHECKBOX_RE = re.compile(r"^[-*+]\s*\[[ xX]\]\s*\S")
_BULLET_RE = re.compile(r"^(?:[-*+]|\d+[.)])\s+(.*)$")


def format_acceptance_criteria(raw_items: list[str] | None) -> str:
    if not raw_items:
        return ""
    lines: list[str] = []
    for raw in raw_items:
        for line in raw.splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            if _CHECKBOX_RE.match(stripped):
                lines.append(stripped)
                continue
            match = _BULLET_RE.match(stripped)
            text = match.group(1).strip() if match else stripped
            if text:
                lines.append(f"- [ ] {text}")
    return "\n".join(lines)


def create_task(
    root: Path,
    *,
    clock: Clock,
    title: str | None = None,
    status: str = "backlog",
    priority: str = "medium",
    features: list[str] | None = None,
    acceptance_criteria: list[str] | None = None,
    light: bool = False,
) -> tuple[TaskRecord, list[str]]:
    _validate_status(status, allowed=("backlog", "active"))
    _validate_priority(priority)
    foundation = load_foundation(root)
    warnings: list[str] = []
    clean_title = (title or "").strip()
    if not clean_title:
        clean_title = "Untitled Task"
        warnings.append("Task title was not provided; using 'Untitled Task'.")
    feature_list = [item.strip() for item in (features or []) if item.strip()]
    known_features = read_feature_ids(root, foundation)
    for feature in feature_list:
        if feature.upper() not in known_features:
            warnings.append(
                f"Feature ID {feature} is not listed in {layout.FEATURE_INDEX}; created anyway."
            )
    task_id = next_task_id(root, foundation)
    now = clock.timestamp()
    meta: dict[str, Any] = {
        "id": task_id,
        "title": clean_title,
        "status": status,
        "priority": priority,
        "created": now,
        "updated": now,
        "features": feature_list,
        "dependsOn": [],
        "checks": [],
        "template": "light" if light else "default",
    }
    template = _template_path(root, "light" if light else "default")
    if not template.is_file():
        raise LoamError(
            "TASK_TEMPLATE_MISSING",
            f"Task template not found: {template.relative_to(root).as_posix()}",
            hint="Restore the task templates under .loam/tasks/templates/ or re-run `loam init`.",
            exit_code=2,
            path=template.relative_to(root).as_posix(),
        )
    template_body = read_text_exact(template).strip("\r\n")
    criteria = format_acceptance_criteria(acceptance_criteria)
    if criteria:
        template_body = replace_section(
            template_body, "Acceptance Criteria", criteria
        ).rstrip("\r\n")
    body = f"# {task_id}: {clean_title}\n\n{template_body}\n"
    text = _render_task_document(meta, body)
    directory = _task_dir(root, "active" if status == "active" else "backlog")
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{task_id}.md"
    if not exclusive_write_text(path, text):
        raise LoamError(
            "TASK_DESTINATION_EXISTS",
            f"Task file already exists: {path.relative_to(root).as_posix()}",
            hint="Re-run the command; task IDs are allocated from existing files.",
            path=path.relative_to(root).as_posix(),
        )
    record = TaskRecord(
        path=path,
        relative_path=path.relative_to(root).as_posix(),
        meta=meta,
        body=parse_document(text).body,
        text=text,
    )
    return record, warnings


def list_tasks(
    root: Path,
    *,
    statuses: list[str] | None = None,
    priority: str | None = None,
    feature: str | None = None,
) -> list[TaskRecord]:
    if statuses:
        for status in statuses:
            if status not in layout.TASK_STATUSES:
                raise LoamError(
                    "TASK_STATUS_INVALID",
                    f"Invalid task status filter: {status}",
                    hint=f"Use statuses from: {', '.join(layout.TASK_STATUSES)}.",
                )
    if priority is not None and priority not in layout.TASK_PRIORITIES:
        raise LoamError(
            "TASK_PRIORITY_INVALID",
            f"Invalid task priority filter: {priority}",
            hint=f"Use a priority from: {', '.join(layout.TASK_PRIORITIES)}.",
        )
    records = iter_tasks(root)
    if statuses:
        wanted = set(statuses)
        records = [record for record in records if record.status in wanted]
    if priority is not None:
        records = [record for record in records if record.priority == priority]
    if feature is not None:
        records = [
            record
            for record in records
            if feature.lower() in {item.lower() for item in record.features}
        ]
    order = {name: index for index, name in enumerate(("backlog", "active", "blocked", "completed"))}
    records.sort(key=lambda record: (order.get(record.status, 99), record.id.upper()))
    return records


def task_json_item(record: TaskRecord) -> dict[str, Any]:
    return {
        "id": record.id,
        "title": record.title,
        "status": record.status,
        "priority": record.priority,
        "updated": str(record.meta.get("updated", "")),
        "features": record.features,
        "dependsOn": record.depends_on,
        "path": record.relative_path,
    }


def _feature_paths(root: Path, record: TaskRecord) -> list[dict[str, Any]]:
    from loam.core.check.validators.features import feature_index_entries

    try:
        foundation: FoundationConfig | None = load_foundation(root)
    except LoamError:
        foundation = None
    index: dict[str, Any] = {}
    for entry in feature_index_entries(root, foundation):
        index.setdefault(entry.id.upper(), entry)
    maps_rel = foundation_rel(layout.FEATURE_MAPS_DIR)
    result: list[dict[str, Any]] = []
    for feature in record.features:
        key = feature.upper()
        indexed = index.get(key)
        path: str | None = None
        exists = False
        if indexed is not None and indexed.target is not None:
            target = Path(indexed.target)
            try:
                path = target.relative_to(root.resolve()).as_posix()
            except ValueError:
                path = target.as_posix()
            exists = target.is_file()
        if path is None:
            candidate_rel = f"{maps_rel}/{feature}.md"
            path = candidate_rel
            exists = (root / candidate_rel).is_file()
        result.append(
            {
                "id": feature,
                "path": path,
                "exists": exists,
                "inIndex": indexed is not None,
            }
        )
    return result


def _template_rel(record: TaskRecord) -> str:
    template = str(record.meta.get("template", "default")).strip() or "default"
    if template == "light":
        return foundation_rel(layout.TASK_LIGHT_TEMPLATE)
    return foundation_rel(layout.TASK_DEFAULT_TEMPLATE)


def task_detail(root: Path, record: TaskRecord) -> dict[str, Any]:
    data = task_json_item(record)
    data.update(
        {
            "template": str(record.meta.get("template", "default")) or "default",
            "templatePath": _template_rel(record),
            "featureIndexPath": foundation_rel(layout.FEATURE_INDEX),
            "featurePaths": _feature_paths(root, record),
            "checksPath": foundation_rel(layout.CHECKS_FILE),
        }
    )
    return data


def show_task(root: Path, task_id: str) -> TaskRecord:
    return _find_task(root, task_id)


def has_completion_evidence(root: Path, record: TaskRecord) -> bool:
    if section_has_content(record.text, "Verification Evidence"):
        return True
    reports_dir = foundation_path(root, layout.VERIFY_REPORTS_DIR)
    if not reports_dir.is_dir():
        return False
    task_id = record.id.lower()
    for report in sorted(reports_dir.glob("verify-*.md")):
        try:
            meta = parse_document(read_text_exact(report)).meta
        except FrontmatterError:
            continue
        if str(meta.get("task", "")).lower() == task_id and meta.get("result") == "passed":
            return True
    return False


def update_task(
    root: Path,
    task_id: str,
    *,
    clock: Clock,
    title: str | None = None,
    priority: str | None = None,
    status: str | None = None,
    feature_ops: list[str] | None = None,
    force: bool = False,
) -> tuple[TaskRecord, TaskRecord]:
    record = _find_task(root, task_id)
    updates: dict[str, Any] = {}
    if title is not None:
        clean_title = title.strip()
        if not clean_title:
            raise LoamError(
                "TASK_TITLE_INVALID",
                "Task title cannot be empty.",
                hint="Provide a non-empty --title value.",
            )
        updates["title"] = clean_title
    if priority is not None:
        _validate_priority(priority)
        updates["priority"] = priority
    if status is not None:
        _validate_status(status, allowed=layout.TASK_STATUSES)
        updates["status"] = status

    ops = feature_ops or []
    if ops:
        features = list(record.features)
        for op in ops:
            if ":" not in op:
                raise LoamError(
                    "TASK_FEATURE_OP_INVALID",
                    f"Invalid --feature operation: {op}",
                    hint="Use --feature add:FEAT-001 or --feature remove:FEAT-001.",
                )
            action, value = op.split(":", 1)
            action = action.strip().lower()
            value = value.strip()
            if action not in ("add", "remove") or not value:
                raise LoamError(
                    "TASK_FEATURE_OP_INVALID",
                    f"Invalid --feature operation: {op}",
                    hint="Use --feature add:FEAT-001 or --feature remove:FEAT-001.",
                )
            if action == "add":
                if value not in features:
                    features.append(value)
            else:
                features = [item for item in features if item.lower() != value.lower()]
        updates["features"] = features

    if not updates:
        raise LoamError(
            "TASK_NO_CHANGES",
            "No task changes requested.",
            hint="Provide at least one of --title, --priority, --status, or --feature.",
        )
    if status == "completed" and not force and not has_completion_evidence(root, record):
        raise LoamError(
            "COMPLETION_BLOCKED",
            f"Task {record.id} cannot be completed without verification evidence.",
            hint=(
                f"Run `loam verify --task {record.id}` first, record evidence in the "
                "task's Verification Evidence section, or pass --force to bypass the guard."
            ),
            exit_code=1,
            path=record.relative_path,
        )

    updates["updated"] = clock.timestamp()
    new_text = update_frontmatter(record.text, updates)
    old_path = record.path
    target_dir_name = {
        "backlog": "backlog",
        "active": "active",
        "blocked": "active",
        "completed": "completed",
    }[status if status is not None else record.status or "backlog"]
    new_path = _task_dir(root, target_dir_name) / old_path.name
    if new_path != old_path and new_path.exists():
        raise LoamError(
            "TASK_DESTINATION_EXISTS",
            f"Cannot move task to {new_path.relative_to(root).as_posix()}: destination already exists.",
            hint="Resolve the duplicate task file before changing status.",
            path=new_path.relative_to(root).as_posix(),
        )
    if new_path != old_path:
        new_path.parent.mkdir(parents=True, exist_ok=True)
        if not exclusive_write_text(new_path, new_text):
            raise LoamError(
                "TASK_DESTINATION_EXISTS",
                f"Cannot move task to {new_path.relative_to(root).as_posix()}: destination already exists.",
                path=new_path.relative_to(root).as_posix(),
            )
        old_path.unlink()
    else:
        atomic_write_text(old_path, new_text)
    updated = TaskRecord(
        path=new_path,
        relative_path=new_path.relative_to(root).as_posix(),
        meta={**record.meta, **updates},
        body=record.body,
        text=new_text,
    )
    return record, updated


def append_task_evidence(
    root: Path, task_id: str, bullet: str, *, clock: Clock
) -> TaskRecord:
    record = _find_task(root, task_id)
    doc = parse_document(record.text)
    new_body = append_to_section(doc.body, "Verification Evidence", bullet)
    base = update_frontmatter(record.text, {"updated": clock.timestamp()})
    updated_doc = parse_document(base)
    prefix = "\ufeff" if updated_doc.bom else ""
    newline = updated_doc.newline
    import re

    from loam.core.markdown.frontmatter import dump_frontmatter

    match = re.match(
        r"^(\ufeff?---\r?\n)(.*?)(\r?\n---\r?\n|\r?\n---$)",
        base,
        flags=re.DOTALL,
    )
    if match is None:
        raise LoamError(
            "TASK_FRONTMATTER_INVALID",
            f"Task {record.id} has invalid frontmatter.",
            hint="Fix the task frontmatter before recording evidence.",
        )
    yaml_text = dump_frontmatter(updated_doc.meta, newline)
    new_text = (
        prefix
        + "---"
        + newline
        + yaml_text
        + "---"
        + newline
        + new_body
    )
    atomic_write_text(record.path, new_text)
    return TaskRecord(
        path=record.path,
        relative_path=record.relative_path,
        meta=updated_doc.meta,
        body=new_body,
        text=new_text,
    )
