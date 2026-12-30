from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from loam.core import layout
from loam.core.clock import Clock
from loam.core.config.schema import CheckItem
from loam.core.errors import LoamError
from loam.core.paths import foundation_path, foundation_rel
from loam.core.reports.writer import write_report
from loam.core.tasks.store import append_task_evidence, show_task
from loam.core.verify.checks import (
    check_in_changed_scope,
    load_checks_validated,
    task_check_ids,
    validate_task_check_ids,
)
from loam.core.verify.git import changed_files
from loam.core.verify.process import run_process

DISPLAY = {
    "passed": "Passed",
    "failed": "Failed",
    "error": "Error",
    "timeout": "Timeout",
    "skipped": "Not Required",
}


@dataclass
class CheckResult:
    id: str
    name: str
    level: str
    status: str
    command: str
    cwd: str = "."
    exit_code: int | None = None
    duration_ms: int = 0
    stdout: str = ""
    stderr: str = ""
    error: str | None = None
    skip_reason: str | None = None

    def to_dict(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "id": self.id,
            "name": self.name,
            "level": self.level,
            "status": self.status,
            "passed": self.status == "passed",
            "command": self.command,
            "cwd": self.cwd,
            "exitCode": self.exit_code,
            "durationMs": self.duration_ms,
            "stdout": self.stdout,
            "stderr": self.stderr,
            "definitionPath": foundation_rel(layout.CHECKS_FILE),
        }
        if self.error is not None:
            data["error"] = self.error
        if self.skip_reason is not None:
            data["skipReason"] = self.skip_reason
        return data


@dataclass
class VerifyReport:
    status: str  # passed | failed
    scope: str  # all | task | changed
    generated_at: str
    duration_ms: int
    results: list[CheckResult] = field(default_factory=list)
    task_id: str | None = None
    base: str | None = None
    changed_files: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    report_path: str | None = None
    task_path: str | None = None

    @property
    def result(self) -> str:
        return self.status

    @property
    def passed_count(self) -> int:
        return sum(1 for item in self.results if item.status == "passed")

    @property
    def failed_count(self) -> int:
        return sum(1 for item in self.results if item.status in ("failed", "error", "timeout"))

    @property
    def skipped_count(self) -> int:
        return sum(1 for item in self.results if item.status == "skipped")

    @property
    def executed_count(self) -> int:
        return self.passed_count + self.failed_count

    @property
    def total(self) -> int:
        return len(self.results)

    @property
    def exit_code(self) -> int:
        return 0 if self.status == "passed" else 1

    @property
    def counts(self) -> dict[str, int]:
        return {
            "executed": self.executed_count,
            "passed": self.passed_count,
            "failed": self.failed_count,
            "skipped": self.skipped_count,
        }

    def to_dict(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "status": self.status,
            "result": self.status,
            "scope": self.scope,
            "generatedAt": self.generated_at,
            "durationMs": self.duration_ms,
            "counts": self.counts,
            "results": [item.to_dict() for item in self.results],
            "changedFiles": self.changed_files,
            "notes": self.notes,
            "checksPath": foundation_rel(layout.CHECKS_FILE),
            "reportsPath": foundation_rel(layout.VERIFY_REPORTS_DIR),
        }
        if self.report_path is not None:
            data["reportPath"] = self.report_path
        if self.task_id is not None:
            data["task"] = self.task_id
        if self.task_path is not None:
            data["taskPath"] = self.task_path
        if self.base is not None:
            data["base"] = self.base
        return data


def _run_check_item(root: Path, item: CheckItem, default_timeout_ms: int) -> CheckResult:
    timeout_ms = item.timeoutMs if item.timeoutMs is not None else default_timeout_ms
    cwd = (root / (item.cwd or ".")).resolve()
    process = run_process(
        item.command,
        cwd=cwd,
        timeout_ms=timeout_ms,
    )
    return CheckResult(
        id=item.id,
        name=item.name,
        level=item.level,
        status=process.status,
        command=item.command,
        cwd=item.cwd or ".",
        exit_code=process.exit_code,
        duration_ms=process.duration_ms,
        stdout=process.stdout,
        stderr=process.stderr,
        error=process.error,
    )


def _skipped(item: CheckItem, reason: str) -> CheckResult:
    return CheckResult(
        id=item.id,
        name=item.name,
        level=item.level,
        status="skipped",
        command=item.command,
        cwd=item.cwd or ".",
        skip_reason=reason,
    )


def _yaml_safe_check(item: CheckResult) -> dict[str, Any]:
    data: dict[str, Any] = {
        "id": item.id,
        "name": item.name,
        "level": item.level,
        "status": item.status,
        "exitCode": item.exit_code,
        "durationMs": item.duration_ms,
    }
    if item.skip_reason is not None:
        data["skipReason"] = item.skip_reason
    if item.error is not None:
        data["error"] = item.error
    return data


def _fenced(text: str) -> list[str]:
    if not text.strip():
        return ["_No output._"]
    return ["```text", text.rstrip("\n").replace("```", "``\\`"), "```"]


def render_report_body(report: VerifyReport) -> str:
    lines = [
        "# Verification Report",
        "",
        "## Summary",
        "",
        f"- Scope: `{report.scope}`",
        f"- Result: `{report.status}`",
        f"- Executed: {report.executed_count}",
        f"- Passed: {report.passed_count}",
        f"- Failed: {report.failed_count}",
        f"- Skipped: {report.skipped_count}",
        f"- Duration: {report.duration_ms / 1000:.1f}s",
    ]
    if report.task_id is not None:
        lines.append(f"- Task: `{report.task_id}`")
    if report.base is not None:
        lines.append(f"- Base: `{report.base}`")
    if report.scope == "changed":
        if report.changed_files:
            lines.append(
                "- Changed files considered: "
                + ", ".join(f"`{path}`" for path in report.changed_files)
            )
        else:
            lines.append("- Changed files considered: none")
    for note in report.notes:
        lines.append(f"- Note: {note}")
    lines.extend(
        [
            "",
            "## Results",
            "",
            "| Check | Level | Result | Exit | Duration (ms) |",
            "| --- | --- | --- | --- | --- |",
        ]
    )
    for result in report.results:
        exit_label = "-" if result.exit_code is None else str(result.exit_code)
        reason = f" ({result.skip_reason})" if result.skip_reason else ""
        lines.append(
            f"| `{result.id}` {result.name} | {result.level} | {DISPLAY.get(result.status, result.status)}{reason} | {exit_label} | {result.duration_ms} |"
        )
    lines.append("")
    for result in report.results:
        lines.extend(
            [
                f"## Check `{result.id}`",
                "",
                f"- Name: {result.name}",
                f"- Level: {result.level}",
                f"- Status: {result.status}",
                f"- Command: `{result.command}`",
                f"- Working directory: `{result.cwd}`",
                f"- Exit code: {'none' if result.exit_code is None else result.exit_code}",
                f"- Duration: {result.duration_ms} ms",
            ]
        )
        if result.skip_reason:
            lines.append(f"- Skipped: {result.skip_reason}")
        if result.error:
            lines.append(f"- Error: {result.error}")
        lines.extend(["", "### Stdout", "", *_fenced(result.stdout), ""])
        lines.extend(["### Stderr", "", *_fenced(result.stderr), ""])
    return "\n".join(lines) + "\n"


def _relative_report_link(task_path: Path, report_path: Path) -> str:
    relative = os.path.relpath(report_path, task_path.parent)
    return relative.replace("\\", "/")


def run_verification(
    root: Path,
    clock: Clock,
    *,
    task_id: str | None = None,
    changed: bool = False,
    base: str | None = None,
) -> VerifyReport:
    root = root.resolve()
    if task_id is not None and (changed or base is not None):
        raise LoamError(
            "USAGE_ERROR",
            "--task and --changed are mutually exclusive.",
            hint="Run either `loam verify --task <ID>` or `loam verify --changed`.",
        )
    if base is not None and not changed:
        changed = True
    config = load_checks_validated(root)
    enabled = [item for item in config.checks if item.enabled]
    if not enabled:
        raise LoamError(
            "NO_CHECKS_ENABLED",
            "No enabled verification checks are configured in .loam/verification/checks.yaml.",
            hint="Add or enable checks in .loam/verification/checks.yaml before running verification.",
            path=foundation_rel(layout.CHECKS_FILE),
        )
    scope = "all"
    notes: list[str] = []
    selected_task_id: str | None = None
    task_checks: list[str] = []
    changed_list: list[str] = []
    if task_id is not None:
        selected_task_id, task_checks = task_check_ids(root, task_id)
        validate_task_check_ids(config.checks, task_checks)
        scope = "task"
    if changed:
        scope = "changed"
        changed_list = changed_files(root, base)
        if not changed_list:
            notes.append(
                "No changed files were detected; only baseline checks without appliesTo ran."
            )

    wall_start = time.perf_counter()
    results: list[CheckResult] = []
    for item in config.checks:
        if not item.enabled:
            results.append(_skipped(item, "disabled"))
            continue
        if scope == "task" and task_checks and item.id not in task_checks:
            results.append(_skipped(item, "not selected by task checks"))
            continue
        if scope == "changed" and not check_in_changed_scope(item, changed_list):
            results.append(_skipped(item, "not in scope for changed files"))
            continue
        results.append(_run_check_item(root, item, config.defaults.timeoutMs))

    failed = any(
        item.status in ("failed", "error", "timeout")
        for item in results
        if item.status != "skipped"
    )
    report = VerifyReport(
        status="failed" if failed else "passed",
        scope=scope,
        generated_at=clock.timestamp(),
        duration_ms=0,
        results=results,
        task_id=selected_task_id,
        base=base,
        changed_files=changed_list,
        notes=notes,
    )
    report.duration_ms = int((time.perf_counter() - wall_start) * 1000)
    meta: dict[str, Any] = {
        "report": "verify",
        "generatedAt": report.generated_at,
        "result": report.status,
        "scope": report.scope,
        "counts": report.counts,
        "checks": [_yaml_safe_check(item) for item in results],
    }
    if report.task_id is not None:
        meta["task"] = report.task_id
    if report.base is not None:
        meta["base"] = report.base
    report_file = write_report(
        foundation_path(root, layout.VERIFY_REPORTS_DIR),
        "verify",
        clock,
        meta,
        render_report_body(report),
    )
    report.report_path = report_file.relative_to(root).as_posix()

    if selected_task_id is not None:
        task_record = show_task(root, selected_task_id)
        report.task_path = task_record.relative_path
        link = _relative_report_link(task_record.path, report_file)
        stamp = report.generated_at
        bullet = (
            f"- {stamp}: Verification {report.status} "
            f"(executed {report.executed_count}, passed {report.passed_count}, "
            f"failed {report.failed_count}, skipped {report.skipped_count}). "
            f"Report: [{report_file.name}]({link})"
        )
        append_task_evidence(root, selected_task_id, bullet, clock=clock)
    return report


def failure_output_lines(report: VerifyReport, max_lines: int = 20) -> list[str]:
    lines: list[str] = []
    for result in report.results:
        if result.status not in ("failed", "error", "timeout"):
            continue
        text = "\n".join(part for part in (result.stdout, result.stderr) if part.strip())
        excerpt = text.strip().splitlines()[-max_lines:] if text.strip() else []
        lines.append(f"[{result.id}] {DISPLAY.get(result.status, result.status)}")
        lines.extend(excerpt or ([result.error] if result.error else []))
    return lines


def render_console_report(report: VerifyReport) -> str:
    lines = ["Verification Report", ""]
    if report.task_id is not None:
        lines.extend([f"Task: {report.task_id}", ""])
    lines.append("Checks:")
    if report.results:
        for result in report.results:
            label = DISPLAY.get(result.status, result.status)
            if label == "Not Required" and result.skip_reason:
                label = "Not Required"
            lines.append(f"  {result.name}: {label}")
    else:
        lines.append("  (none)")
    lines.extend(
        [
            "",
            "Summary:",
            f"  Executed: {report.executed_count}",
            f"  Passed: {report.passed_count}",
            f"  Failed: {report.failed_count}",
            f"  Skipped: {report.skipped_count}",
            f"  Duration: {report.duration_ms / 1000:.1f}s",
            "",
            f"Overall Result: {DISPLAY.get(report.status, report.status)}",
            "",
            "Report:",
            f"  {report.report_path}",
        ]
    )
    return "\n".join(lines)
