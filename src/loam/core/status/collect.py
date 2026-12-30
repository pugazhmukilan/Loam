from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from loam.core import layout
from loam.core.config.load import load_foundation, load_project
from loam.core.errors import FrontmatterError
from loam.core.fs.safe_write import read_text_exact
from loam.core.markdown.frontmatter import parse_document
from loam.core.paths import foundation_path, foundation_rel, loam_dir
from loam.core.reports.writer import latest_report

_CONTEXT_LABELS = {
    "project-overview.md": "Project Overview",
    "architecture.md": "Architecture",
    "conventions.md": "Conventions",
    "constraints.md": "Constraints",
    "glossary.md": "Glossary",
}


@dataclass
class ContextStatus:
    file: str
    label: str
    status: str
    path: str

    def to_dict(self) -> dict[str, str]:
        return {
            "file": self.file,
            "label": self.label,
            "status": self.status,
            "path": self.path,
        }


@dataclass
class StatusReport:
    root: str
    project_name: str
    description: str | None
    foundation_version: str
    initialized_at: str
    updated_at: str
    health: str
    enabled_agents: list[str] = field(default_factory=list)
    skill_roots: list[str] = field(default_factory=list)
    context: list[ContextStatus] = field(default_factory=list)
    discovery_status: str = "pending"
    discovery_confidence: str = "low"
    tasks_backlog: int = 0
    tasks_active: int = 0
    tasks_blocked: int = 0
    tasks_completed: int = 0
    feature_maps: int = 0
    features_needs_update: int = 0
    last_verification: str | None = None
    last_check: str | None = None
    latest_init_report: str | None = None
    latest_verification_report: str | None = None
    latest_check_report: str | None = None
    attention: list[str] = field(default_factory=list)
    current_phase: str | None = None
    current_focus: str | None = None
    blockers: list[str] = field(default_factory=list)
    next_action: str | None = None
    last_handoff: str | None = None
    counts: dict[str, int] = field(default_factory=dict)
    entrypoints: list[dict[str, str]] = field(default_factory=list)
    next_step: dict[str, str | None] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "root": self.root,
            "project": {
                "name": self.project_name,
                "description": self.description,
                "path": foundation_rel(layout.PROJECT_FILE),
            },
            "foundation": {
                "health": self.health,
                "version": self.foundation_version,
                "initializedAt": self.initialized_at,
                "updatedAt": self.updated_at,
                "path": foundation_rel(layout.FOUNDATION_FILE),
            },
            "agents": {
                "enabled": self.enabled_agents,
                "entrypoints": self.entrypoints,
                "skillRoots": self.skill_roots,
            },
            "discovery": {
                "status": self.discovery_status,
                "confidence": self.discovery_confidence,
                "documents": [item.to_dict() for item in self.context],
            },
            "tasks": {
                "backlog": self.tasks_backlog,
                "active": self.tasks_active,
                "blocked": self.tasks_blocked,
                "completed": self.tasks_completed,
                "path": foundation_rel(layout.TASKS_DIR),
                "templatesPath": foundation_rel(layout.TASK_TEMPLATES_DIR),
            },
            "features": {
                "maps": self.feature_maps,
                "needsUpdate": self.features_needs_update,
                "path": foundation_rel(layout.FEATURES_DIR),
                "indexPath": foundation_rel(layout.FEATURE_INDEX),
                "mapsPath": foundation_rel(layout.FEATURE_MAPS_DIR),
            },
            "verification": {
                "lastResult": self.last_verification,
                "reportPath": self.latest_verification_report,
                "checksPath": foundation_rel(layout.CHECKS_FILE),
                "strategyPath": foundation_rel(layout.VERIFICATION_STRATEGY),
                "reportsPath": foundation_rel(layout.VERIFY_REPORTS_DIR),
            },
            "integrity": {
                "lastCheck": self.last_check,
                "reportPath": self.latest_check_report,
                "reportsPath": foundation_rel(layout.VALIDATION_REPORTS_DIR),
            },
            "attention": self.attention,
            "current": {
                "phase": self.current_phase,
                "focus": self.current_focus,
                "blockers": self.blockers,
                "nextAction": self.next_action,
                "lastHandoff": self.last_handoff,
                "statePath": foundation_rel(f"{layout.STATE_DIR}/current-state.md"),
                "handoffsPath": foundation_rel(layout.STATE_HANDOFFS_DIR),
            },
            "reports": {
                "latestInitialization": self.latest_init_report,
                "latestVerification": self.latest_verification_report,
                "latestValidation": self.latest_check_report,
                "directories": {
                    "initialization": foundation_rel(layout.INIT_REPORTS_DIR),
                    "verification": foundation_rel(layout.VERIFY_REPORTS_DIR),
                    "validation": foundation_rel(layout.VALIDATION_REPORTS_DIR),
                },
            },
            "next": self.next_step,
            "counts": self.counts,
        }


def _read_meta(path: Path) -> dict[str, Any]:
    try:
        return parse_document(read_text_exact(path)).meta
    except (OSError, FrontmatterError):
        return {}


def _context_statuses(root: Path) -> list[ContextStatus]:
    context_dir = foundation_path(root, layout.CONTEXT_DIR)
    statuses: list[ContextStatus] = []
    for file_name in layout.CONTEXT_DOCS:
        path = context_dir / file_name
        raw = str(_read_meta(path).get("status", "")).strip().lower() if path.is_file() else ""
        value = raw.capitalize() if raw in layout.CONTEXT_STATUSES else "Pending"
        statuses.append(
            ContextStatus(
                file=file_name,
                label=_CONTEXT_LABELS.get(file_name, file_name),
                status=value,
                path=foundation_rel(f"{layout.CONTEXT_DIR}/{file_name}"),
            )
        )
    return statuses


def _task_scan(
    root: Path, foundation: Any, feature_ids: set[str]
) -> tuple[dict[str, int], list[str]]:
    counts = {"backlog": 0, "active": 0, "blocked": 0, "completed": 0}
    attention: list[str] = []
    tasks_root = foundation_path(root, layout.TASKS_DIR)
    seen_ids: dict[str, str] = {}
    for directory_name in layout.TASK_DIRS:
        directory = tasks_root / directory_name
        if not directory.is_dir():
            continue
        for path in sorted(directory.glob("*.md")):
            if not path.is_file() or path.name.startswith(("_", ".")):
                continue
            rel_path = path.relative_to(root).as_posix()
            try:
                meta = parse_document(read_text_exact(path)).meta
            except (OSError, FrontmatterError) as exc:
                attention.append(f"Task {rel_path} has unreadable frontmatter: {exc}")
                continue
            if not meta:
                attention.append(f"Task {rel_path} is missing frontmatter")
                continue
            task_id = str(meta.get("id", "")).strip()
            status = str(meta.get("status", "")).strip()
            label = task_id or path.stem
            if task_id:
                key = task_id.upper()
                if key in seen_ids:
                    attention.append(
                        f"Duplicate task ID {task_id} in {seen_ids[key]} and {rel_path}"
                    )
                else:
                    seen_ids[key] = rel_path
            if status in counts:
                counts[status] += 1
            else:
                attention.append(f"Task {label} has unknown status `{status}`")
            expected_dir = {
                "backlog": "backlog",
                "active": "active",
                "blocked": "active",
                "completed": "completed",
            }.get(status)
            if expected_dir and expected_dir != directory_name:
                attention.append(
                    f"Task {label} has status `{status}` but is in tasks/{directory_name}/"
                )
            features = meta.get("features") or []
            if isinstance(features, list):
                for feature in features:
                    feature_id = str(feature).strip()
                    if feature_id and feature_id.upper() not in feature_ids:
                        attention.append(
                            f"Task {label} references unknown feature ID {feature_id}"
                        )
    return counts, attention


def _feature_scan(root: Path, foundation: Any) -> tuple[int, int, set[str]]:
    features_dir = foundation_path(root, layout.FEATURES_DIR)
    maps_dir = foundation_path(root, layout.FEATURE_MAPS_DIR)
    total = 0
    needs_update = 0
    ids: set[str] = set()
    if maps_dir.is_dir():
        for path in sorted(maps_dir.glob("*.md")):
            if not path.is_file() or path.name.startswith(("_", ".")):
                continue
            total += 1
            meta = _read_meta(path)
            if str(meta.get("status", "")).strip() == "needs-update":
                needs_update += 1
            if meta.get("id"):
                ids.add(str(meta["id"]).strip().upper())
    index_path = features_dir / "feature-index.md"
    if index_path.is_file():
        prefix = (
            foundation.settings.features.idPrefix if foundation is not None else "FEAT"
        )
        pattern = re.compile(rf"\b{re.escape(prefix)}-\d+\b", re.IGNORECASE)
        try:
            text = read_text_exact(index_path)
        except OSError:
            text = ""
        for match in pattern.finditer(text):
            ids.add(match.group(0).upper())
    return total, needs_update, ids


def _report_result(root: Path, directory_rel: str, prefix: str) -> tuple[str | None, str | None]:
    directory = foundation_path(root, directory_rel)
    path = latest_report(directory, prefix)
    if path is None:
        return None, None
    meta = _read_meta(path)
    raw = str(meta.get("result", "")).strip().lower()
    result = raw.capitalize() if raw in {"passed", "failed"} else None
    return result, path.relative_to(root).as_posix()


def _state_metadata(root: Path) -> tuple[dict[str, Any], str | None]:
    state_dir = foundation_path(root, layout.STATE_DIR)
    state = _read_meta(state_dir / "current-state.md")
    handoff: str | None = None
    handoffs_dir = foundation_path(root, layout.STATE_HANDOFFS_DIR)
    if handoffs_dir.is_dir():
        candidates = sorted(
            path
            for path in handoffs_dir.glob("*.md")
            if path.is_file() and not path.name.startswith(("_", "."))
        )
        if candidates:
            newest = candidates[-1]
            meta = _read_meta(newest)
            value = meta.get("date") or meta.get("updated") or newest.stem
            handoff = str(value)
    return state, handoff


def collect_status(root: Path) -> StatusReport:
    root = root.resolve()
    foundation = load_foundation(root)
    project = load_project(root)
    loam = loam_dir(root)

    context = _context_statuses(root)
    feature_maps, needs_update, feature_ids = _feature_scan(root, foundation)
    task_counts, attention = _task_scan(root, foundation, feature_ids)

    verify_result, verify_path = _report_result(
        root, layout.VERIFY_REPORTS_DIR, "verify"
    )
    check_result, check_path = _report_result(
        root, layout.VALIDATION_REPORTS_DIR, "check"
    )
    init_report = latest_report(
        foundation_path(root, layout.INIT_REPORTS_DIR), "init"
    )
    state, handoff = _state_metadata(root)

    if check_result is None:
        health = "Unchecked"
    elif check_result == "Passed" and not attention:
        health = "Healthy"
    elif check_result == "Failed" or attention:
        health = "Needs attention"
    else:
        health = "Healthy"

    roots = foundation.adapters.skills.roots
    skill_roots = [
        value
        for value in (roots.agents, roots.claude)
        if value is not None and value.strip()
    ]

    counts = {
        "foundationFiles": sum(1 for path in loam.rglob("*") if path.is_file())
        if loam.is_dir()
        else 0,
        "contextDocuments": len(layout.CONTEXT_DOCS),
        "tasksBacklog": task_counts["backlog"],
        "tasksActive": task_counts["active"],
        "tasksBlocked": task_counts["blocked"],
        "tasksCompleted": task_counts["completed"],
        "featureMaps": feature_maps,
        "featuresNeedsUpdate": needs_update,
    }

    blockers_value = state.get("blockers")
    blockers = (
        [str(item) for item in blockers_value]
        if isinstance(blockers_value, list)
        else []
    )
    entrypoints = [
        {"agent": "agents", "path": foundation.foundation.layout.agentsFile},
        *[
            {"agent": entry.agent, "path": entry.path}
            for entry in foundation.adapters.entrypoints
        ],
    ]
    if task_counts["blocked"] > 0:
        next_step: dict[str, str | None] = {
            "command": "loam task list --status blocked",
            "path": foundation_rel(f"{layout.TASKS_DIR}/active"),
        }
    elif (verify_result or "").lower() == "failed":
        next_step = {
            "command": "loam verify",
            "path": foundation_rel(layout.CHECKS_FILE),
        }
    else:
        next_step = {
            "command": "loam task list",
            "path": foundation_rel(layout.TASKS_DIR),
        }
    return StatusReport(
        root=str(root),
        project_name=project.project.name,
        description=project.project.description,
        foundation_version=foundation.foundation.version,
        initialized_at=foundation.foundation.initializedAt,
        updated_at=foundation.foundation.updatedAt,
        health=health,
        enabled_agents=list(foundation.adapters.enabled),
        skill_roots=skill_roots,
        context=context,
        discovery_status=project.discovery.status,
        discovery_confidence=project.discovery.confidence,
        tasks_backlog=task_counts["backlog"],
        tasks_active=task_counts["active"],
        tasks_blocked=task_counts["blocked"],
        tasks_completed=task_counts["completed"],
        feature_maps=feature_maps,
        features_needs_update=needs_update,
        last_verification=verify_result,
        last_check=check_result,
        latest_init_report=init_report.relative_to(root).as_posix()
        if init_report is not None
        else None,
        latest_verification_report=verify_path,
        latest_check_report=check_path,
        attention=attention,
        current_phase=str(state["phase"]) if state.get("phase") is not None else None,
        current_focus=str(state["focus"]) if state.get("focus") is not None else None,
        blockers=blockers,
        next_action=(
            str(state["nextAction"]) if state.get("nextAction") is not None else None
        ),
        last_handoff=handoff,
        counts=counts,
        entrypoints=entrypoints,
        next_step=next_step,
    )
