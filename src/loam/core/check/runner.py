from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from loam.core import layout
from loam.core.check.types import (
    CATEGORY_ORDER,
    CategoryResult,
    CheckContext,
    CheckReport,
    Finding,
)
from loam.core.check.validators import (
    adapters,
    configuration,
    documentation,
    features,
    instructions,
    skills,
    structure,
    tasks,
    workflows,
)
from loam.core.clock import Clock
from loam.core.config.load import load_checks, load_foundation, load_project
from loam.core.config.schema import ChecksConfig, FoundationConfig, ProjectConfig
from loam.core.errors import LoamError
from loam.core.paths import foundation_path
from loam.core.reports.writer import write_report

Validator = Callable[[CheckContext], list[Finding]]

VALIDATORS: dict[str, Validator] = {
    "structure": structure.validate,
    "configuration": configuration.validate,
    "instruction-references": instructions.validate,
    "agent-integration": adapters.validate,
    "task-documents": tasks.validate,
    "feature-maps": features.validate,
    "skills": skills.validate,
    "workflows": workflows.validate,
    "documentation": documentation.validate,
}


def _load_configs(
    root: Path,
) -> tuple[
    FoundationConfig | None,
    ProjectConfig | None,
    ChecksConfig | None,
    list[tuple[str, LoamError]],
]:
    errors: list[tuple[str, LoamError]] = []
    foundation: FoundationConfig | None = None
    project: ProjectConfig | None = None
    checks: ChecksConfig | None = None
    try:
        foundation = load_foundation(root)
    except LoamError as exc:
        errors.append(("foundation", exc))
    try:
        project = load_project(root)
    except LoamError as exc:
        errors.append(("project", exc))
    try:
        checks = load_checks(root)
    except LoamError as exc:
        errors.append(("checks", exc))
    return foundation, project, checks, errors


def _report_meta(report: CheckReport) -> dict[str, Any]:
    categories: dict[str, dict[str, Any]] = {}
    for category in report.categories:
        categories[category.name] = {
            "status": "failed" if category.errors else "passed",
            "errors": len(category.errors),
            "warnings": len(category.warnings),
            "info": len(category.infos),
        }
    return {
        "report": "check",
        "generatedAt": report.checked_at,
        "result": report.status,
        "counts": {
            "errors": len(report.errors),
            "warnings": len(report.warnings),
            "info": len(report.infos),
        },
        "categories": categories,
    }


def _render_issue(finding: Finding) -> list[str]:
    label = finding.severity.upper()
    lines = [f"    [{finding.code}] {finding.message}"]
    if finding.path:
        lines.append(f"    path: {finding.path}")
    if finding.hint:
        lines.append(f"    hint: {finding.hint}")
    if finding.severity != "error" and finding.severity != "warning":
        lines[0] = f"    {label}: [{finding.code}] {finding.message}"
    return lines


def render_console_report(report: CheckReport) -> str:
    lines = ["Foundation Validation", ""]
    for category in report.categories:
        label = "Failed" if category.errors else "Passed"
        lines.append(f"{category.display_name}: {label}")
    lines.append("")
    lines.append("Issues:")
    has_issues = False
    for severity, label in (
        ("error", "ERROR"),
        ("warning", "WARNING"),
        ("info", "INFO"),
    ):
        group = [
            finding
            for category in report.categories
            for finding in category.findings
            if finding.severity == severity
        ]
        if not group:
            continue
        has_issues = True
        lines.append(f"  {label}:")
        for finding in group:
            lines.extend(_render_issue(finding))
    if not has_issues:
        lines.append("  None")
    passed = sum(1 for category in report.categories if not category.errors)
    failed = len(report.categories) - passed
    lines.extend(
        [
            "",
            "Summary:",
            f"  Passed: {passed}",
            f"  Failed: {failed}",
            f"  Warnings: {len(report.warnings)}",
            "",
            f"Result: {'Failed' if report.errors else 'Passed'}",
        ]
    )
    if report.report_path:
        lines.extend(["", "Report:", f"  {report.report_path}"])
    return "\n".join(lines)


def render_report_body(report: CheckReport) -> str:
    lines = ["# Foundation Validation", "", render_console_report(report), ""]
    if any(category.findings for category in report.categories):
        lines.extend(["## Issue Details", ""])
        for category in report.categories:
            if not category.findings:
                continue
            lines.append(f"### {category.display_name}")
            lines.append("")
            for finding in category.findings:
                title = f"`[{finding.code}]` ({finding.severity.upper()}) {finding.message}"
                lines.append(f"- {title}")
                if finding.path:
                    lines.append(f"  - Path: `{finding.path}`")
                if finding.hint:
                    lines.append(f"  - Hint: {finding.hint}")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def run_checks(root: Path, clock: Clock) -> CheckReport:
    root = root.resolve()
    foundation, project, checks, errors = _load_configs(root)
    ctx = CheckContext(
        root=root,
        foundation=foundation,
        project=project,
        checks=checks,
        config_errors=errors,
    )
    categories: list[CategoryResult] = []
    for name, display in CATEGORY_ORDER:
        validator = VALIDATORS[name]
        try:
            findings = validator(ctx)
        except Exception as exc:  # pragma: no cover - defensive boundary
            findings = [
                Finding(
                    category=name,
                    severity="error",
                    code="CHECK_VALIDATOR_ERROR",
                    message=f"Validator `{name}` failed unexpectedly: {exc}",
                    hint="This is a LOAM defect; report the error with the command output.",
                )
            ]
        categories.append(
            CategoryResult(name=name, display_name=display, findings=list(findings))
        )
    report = CheckReport(checked_at=clock.timestamp(), categories=categories)
    reports_dir = foundation_path(root, layout.VALIDATION_REPORTS_DIR)
    path = write_report(
        reports_dir,
        "check",
        clock,
        _report_meta(report),
        render_report_body(report),
    )
    report.report_path = path.relative_to(root).as_posix()
    return report
