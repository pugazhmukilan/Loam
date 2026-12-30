from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

from loam.core import layout
from loam.core.config.schema import ChecksConfig, FoundationConfig, ProjectConfig
from loam.core.errors import LoamError
from loam.core.paths import foundation_rel

Severity = Literal["error", "warning", "info"]

CATEGORY_ORDER: tuple[tuple[str, str], ...] = (
    ("structure", "Structure"),
    ("configuration", "Configuration"),
    ("instruction-references", "Instruction References"),
    ("agent-integration", "Agent Integration"),
    ("task-documents", "Task Documents"),
    ("feature-maps", "Feature Maps"),
    ("skills", "Skills"),
    ("workflows", "Workflows"),
    ("documentation", "Documentation"),
)


@dataclass
class Finding:
    category: str
    severity: Severity
    code: str
    message: str
    path: str | None = None
    hint: str | None = None

    def to_dict(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "category": self.category,
            "severity": self.severity,
            "code": self.code,
            "message": self.message,
        }
        if self.path is not None:
            data["path"] = self.path
        if self.hint is not None:
            data["hint"] = self.hint
        return data


@dataclass
class CategoryResult:
    name: str
    display_name: str
    findings: list[Finding] = field(default_factory=list)

    @property
    def errors(self) -> list[Finding]:
        return [item for item in self.findings if item.severity == "error"]

    @property
    def warnings(self) -> list[Finding]:
        return [item for item in self.findings if item.severity == "warning"]

    @property
    def infos(self) -> list[Finding]:
        return [item for item in self.findings if item.severity == "info"]

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "displayName": self.display_name,
            "status": "failed" if self.errors else "passed",
            "summary": {
                "errors": len(self.errors),
                "warnings": len(self.warnings),
                "info": len(self.infos),
            },
            "findings": [finding.to_dict() for finding in self.findings],
        }


@dataclass
class CheckContext:
    root: Path
    foundation: FoundationConfig | None
    project: ProjectConfig | None
    checks: ChecksConfig | None
    config_errors: list[tuple[str, LoamError]] = field(default_factory=list)


@dataclass
class CheckReport:
    checked_at: str
    categories: list[CategoryResult] = field(default_factory=list)
    report_path: str | None = None

    @property
    def errors(self) -> list[Finding]:
        return [finding for cat in self.categories for finding in cat.errors]

    @property
    def warnings(self) -> list[Finding]:
        return [finding for cat in self.categories for finding in cat.warnings]

    @property
    def infos(self) -> list[Finding]:
        return [finding for cat in self.categories for finding in cat.infos]

    @property
    def status(self) -> str:
        return "failed" if self.errors else "passed"

    @property
    def exit_code(self) -> int:
        return 1 if self.errors else 0

    def to_dict(self) -> dict[str, Any]:
        if self.status == "failed":
            next_step = {"command": "loam check", "path": self.report_path}
        else:
            next_step = {
                "command": "loam verify",
                "path": foundation_rel(layout.CHECKS_FILE),
            }
        return {
            "status": self.status,
            "checkedAt": self.checked_at,
            "reportPath": self.report_path,
            "summary": {
                "errors": len(self.errors),
                "warnings": len(self.warnings),
                "info": len(self.infos),
            },
            "categories": [category.to_dict() for category in self.categories],
            "next": next_step,
        }
