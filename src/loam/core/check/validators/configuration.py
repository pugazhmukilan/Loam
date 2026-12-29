from __future__ import annotations

from loam.core import layout
from loam.core.check.types import CheckContext, Finding
from loam.core.check.validators.common import finding

CATEGORY = "configuration"


def _validate_foundation(ctx: CheckContext) -> list[Finding]:
    foundation = ctx.foundation
    if foundation is None:
        return []
    findings: list[Finding] = []
    path = f"{layout.FOUNDATION_DIR}/{layout.FOUNDATION_FILE}"
    if foundation.schemaVersion != layout.SCHEMA_VERSION:
        findings.append(
            finding(
                CATEGORY,
                "error",
                "CONFIG_SCHEMA_VERSION",
                f"Unsupported foundation schemaVersion: {foundation.schemaVersion}",
                path=path,
                hint=f"Expected schemaVersion {layout.SCHEMA_VERSION}.",
            )
        )
    known_modules = set(layout.MODULES)
    for module in foundation.modules:
        if module not in known_modules:
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "CONFIG_UNKNOWN_MODULE",
                    f"Unknown module in foundation.yaml: {module}",
                    path=path,
                    hint="Known modules: " + ", ".join(layout.MODULES),
                )
            )
    return findings


def _validate_project(ctx: CheckContext) -> list[Finding]:
    project = ctx.project
    if project is None:
        return []
    findings: list[Finding] = []
    path = f"{layout.FOUNDATION_DIR}/{layout.PROJECT_FILE}"
    if project.schemaVersion != layout.SCHEMA_VERSION:
        findings.append(
            finding(
                CATEGORY,
                "error",
                "CONFIG_SCHEMA_VERSION",
                f"Unsupported project schemaVersion: {project.schemaVersion}",
                path=path,
                hint=f"Expected schemaVersion {layout.SCHEMA_VERSION}.",
            )
        )
    if not project.project.name.strip():
        findings.append(
            finding(
                CATEGORY,
                "error",
                "CONFIG_PROJECT_NAME_EMPTY",
                "project.name must not be empty.",
                path=path,
            )
        )
    if project.discovery.confidence not in layout.CONFIDENCES:
        findings.append(
            finding(
                CATEGORY,
                "error",
                "CONFIG_CONFIDENCE_INVALID",
                f"Invalid discovery.confidence: {project.discovery.confidence}",
                path=path,
                hint="Use high, medium, or low.",
            )
        )
    if not project.verification.configured:
        findings.append(
            finding(
                CATEGORY,
                "warning",
                "VERIFICATION_NOT_CONFIGURED",
                "Verification is not marked as configured in project.yaml (verification.configured: false).",
                path=path,
                hint="Validate checks in .loam/verification/checks.yaml, then set verification.configured: true.",
            )
        )
    return findings


def _validate_checks(ctx: CheckContext) -> list[Finding]:
    checks = ctx.checks
    if checks is None:
        return []
    findings: list[Finding] = []
    path = f"{layout.FOUNDATION_DIR}/{layout.CHECKS_FILE}"
    if checks.schemaVersion != layout.SCHEMA_VERSION:
        findings.append(
            finding(
                CATEGORY,
                "error",
                "CONFIG_SCHEMA_VERSION",
                f"Unsupported checks schemaVersion: {checks.schemaVersion}",
                path=path,
                hint=f"Expected schemaVersion {layout.SCHEMA_VERSION}.",
            )
        )
    if checks.defaults.timeoutMs <= 0:
        findings.append(
            finding(
                CATEGORY,
                "error",
                "CHECKS_TIMEOUT_INVALID",
                "defaults.timeoutMs must be a positive integer.",
                path=path,
            )
        )
    seen_ids: set[str] = set()
    for item in checks.checks:
        if not item.id.strip():
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "CHECK_ID_INVALID",
                    "A verification check has an empty id.",
                    path=path,
                )
            )
        elif item.id in seen_ids:
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "CHECK_DUPLICATE_ID",
                    f"Duplicate verification check id: {item.id}",
                    path=path,
                )
            )
        seen_ids.add(item.id)
        if item.level not in layout.CHECK_LEVELS:
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "CHECK_LEVEL_INVALID",
                    f"Check `{item.id}` has invalid level `{item.level}`.",
                    path=path,
                    hint="Allowed levels: " + ", ".join(layout.CHECK_LEVELS),
                )
            )
        if not item.command.strip():
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "CHECK_COMMAND_EMPTY",
                    f"Check `{item.id}` has an empty command.",
                    path=path,
                )
            )
        if item.timeoutMs is not None and item.timeoutMs <= 0:
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "CHECKS_TIMEOUT_INVALID",
                    f"Check `{item.id}` timeoutMs must be positive.",
                    path=path,
                )
            )
    if not checks.checks:
        findings.append(
            finding(
                CATEGORY,
                "warning",
                "VERIFICATION_NO_CHECKS",
                "No verification checks are configured in checks.yaml.",
                path=path,
                hint="Enable and validate checks from detected command candidates.",
            )
        )
    return findings


def validate(ctx: CheckContext) -> list[Finding]:
    findings: list[Finding] = []
    labels = {
        "foundation": f"{layout.FOUNDATION_DIR}/{layout.FOUNDATION_FILE}",
        "project": f"{layout.FOUNDATION_DIR}/{layout.PROJECT_FILE}",
        "checks": f"{layout.FOUNDATION_DIR}/{layout.CHECKS_FILE}",
    }
    for name, error in ctx.config_errors:
        if error.code == "CONFIG_MISSING":
            continue
        findings.append(
            finding(
                CATEGORY,
                "error",
                error.code or "CONFIG_INVALID",
                error.message,
                path=labels.get(name, name),
                hint=error.hint,
            )
        )
    findings.extend(_validate_foundation(ctx))
    findings.extend(_validate_project(ctx))
    findings.extend(_validate_checks(ctx))
    return findings
