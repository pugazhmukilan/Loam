from __future__ import annotations

from typing import Any

from loam.core.adapters.sync_run import SyncResult
from loam.core.check.types import CheckReport
from loam.core.init.apply import InitResult
from loam.core.status.collect import StatusReport
from loam.core.tasks.store import TaskRecord, task_json_item
from loam.core.verify.runner import failure_output_lines, render_console_report


def render_error(message: str, hint: str | None = None) -> str:
    lines = [f"Error: {message}"]
    if hint:
        lines.append(f"Hint: {hint}")
    return "\n".join(lines)


def _init_file_label(path: str, strategy: str) -> str:
    if strategy == "managed-block":
        return f"{path} (managed block)"
    return path


def _init_skill_roots(result: InitResult) -> list[str]:
    return [root for root in result.skill_roots.values() if root]


def _skill_count(result: InitResult, root: str, paths: list[str]) -> int:
    prefix = f"{root}/"
    return sum(1 for path in paths if path.startswith(prefix))


def _init_created_lines(result: InitResult) -> list[str]:
    lines: list[str] = []
    roots = _init_skill_roots(result)
    for item in result.created:
        if item.path.startswith(".loam/"):
            continue
        if any(item.path.startswith(f"{root}/") for root in roots):
            continue
        lines.append(_init_file_label(item.path, item.strategy))
    if any(item.path.startswith(".loam/") for item in result.created):
        lines.append(".loam/")
    for root in roots:
        count = _skill_count(result, root, result.seeded_skills)
        if count:
            lines.append(f"{root}/ ({count} skills)")
    return lines


def render_init(result: InitResult) -> str:
    discovery = result.discovery
    if result.dry_run:
        status = "Would initialize (dry run)"
    elif result.conflicts:
        status = "Initialized with conflicts"
    else:
        status = "Initialized"
    lines = [
        "Agent Foundation Initialization",
        "",
        f"Project: {discovery.project_name}",
        "",
        "Foundation:",
        f"  Status: {status}",
        "",
        "Created:",
    ]
    created_lines = _init_created_lines(result)
    if created_lines:
        lines.extend(f"  {line}" for line in created_lines)
    else:
        lines.append("  (none)")
    if result.updated:
        lines.extend(["", "Updated:"])
        for item in result.updated:
            lines.append(f"  {_init_file_label(item.path, item.strategy)}")
    if result.preserved:
        lines.extend(["", "Preserved:"])
        for item in result.preserved:
            lines.append(f"  {_init_file_label(item.path, item.strategy)}")
    if result.conflicts:
        lines.extend(["", "Conflicts:"])
        for item in result.conflicts:
            suffix = f" — {item.message}" if item.message else ""
            lines.append(f"  {item.path}{suffix}")
    roots = _init_skill_roots(result)
    lines.extend(
        [
            "",
            "Agents:",
            f"  Enabled: {', '.join(result.enabled_agents)}",
            f"  Skill Roots: {', '.join(roots) if roots else '(none)'}",
            "",
            "Project Discovery:",
            f"  Project overview: {'Discovered' if discovery.has_structure else 'Pending investigation'}",
            "  Architecture: Pending investigation",
            "  Coding conventions: "
            + ("Partially discovered" if discovery.ecosystems else "Pending investigation"),
            "  Features: Pending investigation",
            "  Tasks: None",
            "",
            "Existing Files:",
            f"  Preserved: {'Yes' if result.preserved or result.existing_skills else 'No'}",
            "",
            "Initialization Report:",
        ]
    )
    lines.append(f"  {result.report_path}" if result.report_path else "  (dry run: no report written)")
    lines.extend(
        [
            "",
            "Next Steps:",
            "  - Review discovered project information.",
            "  - Validate project conventions.",
            "  - Configure verification checks in .loam/verification/checks.yaml.",
            "  - Investigate architecture.",
        ]
    )
    return "\n".join(lines)


def render_status(report: StatusReport) -> str:
    lines = [
        "Agent Foundation Status",
        "",
        "Foundation:",
        f"  Status: {report.health}",
        f"  Version: {report.foundation_version}",
        "",
        "Agents:",
        f"  Enabled: {', '.join(report.enabled_agents) if report.enabled_agents else '(none)'}",
        f"  Skill Roots: {', '.join(report.skill_roots) if report.skill_roots else '(none)'}",
        "",
        "Project Discovery:",
    ]
    for item in report.context:
        lines.append(f"  {item.label}: {item.status}")
    lines.extend(
        [
            "",
            "Tasks:",
            f"  Backlog: {report.tasks_backlog}",
            f"  Active: {report.tasks_active}",
            f"  Blocked: {report.tasks_blocked}",
            f"  Completed: {report.tasks_completed}",
            "",
            "Features:",
            f"  Feature Maps: {report.feature_maps}",
            f"  Needs Update: {report.features_needs_update}",
            "",
            "Verification:",
            f"  Last Result: {report.last_verification or 'Not run'}",
            "",
            "Foundation Integrity:",
            f"  Last Check: {report.last_check or 'Not run'}",
            "",
            "Attention:",
        ]
    )
    if report.attention:
        for attention_item in report.attention:
            lines.append(f"  - {attention_item}")
    else:
        lines.append("  (none)")
    return "\n".join(lines)


def render_task_created(record: TaskRecord, warnings: list[str], sections: list[str]) -> str:
    lines = [
        "Task Created",
        "",
        f"  ID: {record.id}",
        f"  Title: {record.title}",
        f"  Status: {record.status}",
        f"  Priority: {record.priority}",
        f"  Location: {record.relative_path}",
        "",
        "Sections:",
    ]
    for section in sections:
        lines.append(f"  - {section}")
    if warnings:
        lines.extend(["", "Warnings:"])
        for warning in warnings:
            lines.append(f"  - {warning}")
    lines.extend(
        [
            "",
            "Next Step:",
            f"  Review and complete {record.relative_path}, then run `loam task update {record.id} --status active` when work begins.",
        ]
    )
    return "\n".join(lines)


def render_task_list(records: list[TaskRecord]) -> str:
    if not records:
        return "Tasks\n\nNo tasks found."
    lines = ["Tasks", ""]
    current_group: str | None = None
    for record in records:
        group = record.status.capitalize()
        if group != current_group:
            current_group = group
            if len(lines) > 2:
                lines.append("")
            lines.append(f"{group}:")
        lines.append(
            f"  {record.id}  {record.title}  [{record.priority}]  {record.meta.get('updated', '')}"
        )
    return "\n".join(lines)


def render_task_show(record: TaskRecord) -> str:
    return f"Location: {record.relative_path}\n\n{record.text.rstrip()}\n"


def render_task_updated(before: TaskRecord, after: TaskRecord) -> str:
    lines = [
        "Task Updated",
        "",
        f"  ID: {after.id}",
        f"  Title: {before.title} -> {after.title}" if before.title != after.title else f"  Title: {after.title}",
        f"  Status: {before.status} -> {after.status}" if before.status != after.status else f"  Status: {after.status}",
        f"  Priority: {before.priority} -> {after.priority}" if before.priority != after.priority else f"  Priority: {after.priority}",
        f"  Features: {', '.join(before.features) if before.features else '(none)'} -> {', '.join(after.features) if after.features else '(none)'}",
        f"  Location: {before.relative_path} -> {after.relative_path}" if before.relative_path != after.relative_path else f"  Location: {after.relative_path}",
    ]
    return "\n".join(lines)


def render_check(report: CheckReport) -> str:
    from loam.core.check.runner import render_console_report

    return render_console_report(report)


def render_verify(report: Any) -> str:
    text = render_console_report(report)
    if report.status != "passed":
        failures = failure_output_lines(report)
        if failures:
            text += "\n\nFailure Output:\n" + "\n".join(f"  {line}" for line in failures)
    return text


def render_sync(result: SyncResult) -> str:
    lines = ["Skill Synchronization", ""]
    if result.check:
        lines.append("Mode: Check (no files written)")
    lines.append(f"In Sync: {len(result.in_sync)}")
    if result.skill_actions:
        lines.extend(["", "Pending Actions:" if result.check else "Skill Actions:"])
        for action in result.skill_actions:
            detail = f" ({action.message})" if action.message else ""
            lines.append(
                f"  {action.kind}: {action.skill} {action.source or ''} -> {action.target or ''}{detail}".rstrip()
            )
    if result.entry_actions:
        lines.extend(["", "Entry Files:"])
        for entry in result.entry_actions:
            lines.append(f"  {entry.path}: {entry.action}")
    if result.conflicts:
        lines.extend(["", "Conflicts:"])
        for conflict in result.conflicts:
            lines.append(f"  {conflict.skill}: {conflict.message}")
    lines.extend(["", f"Result: {'Conflicts' if result.conflicts else ('Pending' if result.pending else 'Synced')}"])
    return "\n".join(lines)


def render_task_flat(record: TaskRecord) -> dict[str, Any]:
    return task_json_item(record)
