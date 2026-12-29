from __future__ import annotations

from pathlib import Path
from typing import Any

from loam.core import layout
from loam.core.check.types import CheckContext, Finding
from loam.core.check.validators.common import finding, rel
from loam.core.check.validators.features import feature_index_entries
from loam.core.errors import FrontmatterError
from loam.core.fs.safe_write import read_text_exact
from loam.core.markdown.frontmatter import parse_document
from loam.core.markdown.sections import get_section
from loam.core.paths import foundation_path
from loam.core.tasks.store import TaskRecord, has_completion_evidence

CATEGORY = "task-documents"
_STATUS_DIR = {
    "backlog": "backlog",
    "active": "active",
    "blocked": "active",
    "completed": "completed",
}
_PLACEHOLDER_TITLES = {
    "untitled task",
    "untitled",
    "tbd",
    "todo",
    "placeholder",
    "task title",
}


def validate(ctx: CheckContext) -> list[Finding]:
    root = ctx.root
    findings: list[Finding] = []
    tasks_root = foundation_path(root, layout.TASKS_DIR)
    records: list[tuple[TaskRecord, str, Path]] = []
    seen_ids: dict[str, str] = {}

    for directory_name in layout.TASK_DIRS:
        directory = tasks_root / directory_name
        if not directory.is_dir():
            continue
        for path in sorted(directory.glob("*.md")):
            if not path.is_file() or path.name.startswith(("_", ".")):
                continue
            rel_path = rel(root, path)
            try:
                text = read_text_exact(path)
                doc = parse_document(text)
            except FrontmatterError as exc:
                findings.append(
                    finding(
                        CATEGORY,
                        "error",
                        "TASK_FRONTMATTER_INVALID",
                        f"Invalid task frontmatter in {rel_path}: {exc}",
                        path=rel_path,
                        hint="Fix the YAML frontmatter.",
                    )
                )
                continue
            if not doc.has_frontmatter or not doc.meta:
                findings.append(
                    finding(
                        CATEGORY,
                        "error",
                        "TASK_FRONTMATTER_MISSING",
                        f"Task document has no frontmatter: {rel_path}",
                        path=rel_path,
                        hint="Add required task frontmatter fields.",
                    )
                )
                continue
            meta: dict[str, Any] = dict(doc.meta)
            record = TaskRecord(
                path=path,
                relative_path=rel_path,
                meta=meta,
                body=doc.body,
                text=text,
            )
            records.append((record, directory_name, path))

            for required_field in layout.TASK_FIELDS:
                value = meta.get(required_field)
                if value is None or (isinstance(value, str) and not value.strip()):
                    findings.append(
                        finding(
                            CATEGORY,
                            "error",
                            "TASK_FRONTMATTER_INVALID",
                            f"Task frontmatter is missing required field `{required_field}`: {rel_path}",
                            path=rel_path,
                            hint="Required fields: id, title, status, priority, created, updated.",
                        )
                    )
            for list_field in ("features", "dependsOn", "checks"):
                value = meta.get(list_field, [])
                if value is not None and (
                    not isinstance(value, list)
                    or not all(isinstance(item, str) for item in value)
                ):
                    findings.append(
                        finding(
                            CATEGORY,
                            "error",
                            "TASK_FRONTMATTER_INVALID",
                            f"Task frontmatter field `{list_field}` must be a list of strings: {rel_path}",
                            path=rel_path,
                        )
                    )
            template_value = meta.get("template", "default")
            if template_value not in layout.TASK_TEMPLATES:
                findings.append(
                    finding(
                        CATEGORY,
                        "error",
                        "TASK_FRONTMATTER_INVALID",
                        f"Unknown task template `{template_value}` in {rel_path}.",
                        path=rel_path,
                        hint="Use template: default or template: light.",
                    )
                )

            task_id = str(meta.get("id", "")).strip()
            status = str(meta.get("status", "")).strip()
            priority = str(meta.get("priority", "")).strip()
            title = str(meta.get("title", "")).strip()

            if task_id:
                if path.stem.upper() != task_id.upper():
                    findings.append(
                        finding(
                            CATEGORY,
                            "error",
                            "TASK_ID_FILENAME_MISMATCH",
                            f"Task id `{task_id}` does not match filename `{path.name}`.",
                            path=rel_path,
                            hint="Task filenames must be TASK-NNN.md matching frontmatter id.",
                        )
                    )
                key = task_id.upper()
                if key in seen_ids:
                    findings.append(
                        finding(
                            CATEGORY,
                            "error",
                            "TASK_DUPLICATE_ID",
                            f"Duplicate task ID `{task_id}` in {rel_path} and {seen_ids[key]}.",
                            path=rel_path,
                            hint="Each task must have a unique ID; remove or rename the duplicate.",
                        )
                    )
                else:
                    seen_ids[key] = rel_path

            if status and status not in layout.TASK_STATUSES:
                findings.append(
                    finding(
                        CATEGORY,
                        "error",
                        "TASK_STATUS_INVALID",
                        f"Unknown task status `{status}` in {rel_path}.",
                        path=rel_path,
                        hint="Use backlog, active, blocked, or completed.",
                    )
                )
            elif status:
                expected_dir = _STATUS_DIR.get(status)
                if expected_dir and expected_dir != directory_name:
                    findings.append(
                        finding(
                            CATEGORY,
                            "error",
                            "TASK_DIRECTORY_MISMATCH",
                            f"Task `{task_id or path.stem}` has status `{status}` but is located in tasks/{directory_name}/.",
                            path=rel_path,
                            hint=f"Move the file to tasks/{expected_dir}/ or correct its status.",
                        )
                    )
            if priority and priority not in layout.TASK_PRIORITIES:
                findings.append(
                    finding(
                        CATEGORY,
                        "error",
                        "TASK_PRIORITY_INVALID",
                        f"Unknown task priority `{priority}` in {rel_path}.",
                        path=rel_path,
                        hint="Use low, medium, high, or critical.",
                    )
                )
            if template_value == "default":
                for section in layout.TASK_REQUIRED_SECTIONS:
                    if get_section(doc.body, section) is None:
                        findings.append(
                            finding(
                                CATEGORY,
                                "warning",
                                "TASK_SECTION_MISSING",
                                f"Task `{task_id or path.stem}` is missing the `## {section}` section.",
                                path=rel_path,
                                hint=f"Restore the `{section}` section from the task template.",
                            )
                        )
            if title.lower() in _PLACEHOLDER_TITLES or (
                title.startswith("<") and title.endswith(">")
            ):
                findings.append(
                    finding(
                        CATEGORY,
                        "warning",
                        "TASK_TITLE_PLACEHOLDER",
                        f"Task `{task_id or path.stem}` still uses a placeholder title.",
                        path=rel_path,
                        hint="Update the task title with `loam task update <ID> --title ...`.",
                    )
                )
            if status == "completed" and not has_completion_evidence(root, record):
                findings.append(
                    finding(
                        CATEGORY,
                        "warning",
                        "TASK_COMPLETED_WITHOUT_EVIDENCE",
                        f"Completed task `{task_id or path.stem}` has no verification evidence.",
                        path=rel_path,
                        hint="Run `loam verify --task <ID>` or record evidence in Verification Evidence.",
                    )
                )

    feature_ids = {
        entry.id.upper() for entry in feature_index_entries(root, ctx.foundation)
    }
    known_task_ids = set(seen_ids)
    for record, _, _ in records:
        task_label = record.id or record.path.stem
        for dependency in record.depends_on:
            if dependency.upper() not in known_task_ids:
                findings.append(
                    finding(
                        CATEGORY,
                        "error",
                        "TASK_UNKNOWN_DEPENDENCY",
                        f"Task `{task_label}` depends on unknown task ID `{dependency}`.",
                        path=record.relative_path,
                        hint="Reference an existing task ID or remove the dependency.",
                    )
                )
        for feature in record.features:
            if feature.upper() not in feature_ids:
                findings.append(
                    finding(
                        CATEGORY,
                        "error",
                        "TASK_UNKNOWN_FEATURE",
                        f"Task `{task_label}` references unknown feature ID `{feature}`.",
                        path=record.relative_path,
                        hint="Add the feature to features/feature-index.md or correct the reference.",
                    )
                )
    return findings
