from __future__ import annotations

import json
from typing import Any

import yaml

from loam.core.clock import Clock
from loam.core.config.schema import (
    DiscoveryStatus,
    ProjectConfig,
    ProjectInfo,
    ProjectPaths,
    ProjectVerification,
)
from loam.core.discovery.types import DiscoveryResult
from loam.core.init.check_candidates import collect_check_candidates
from loam.core.markdown.frontmatter import dump_frontmatter


def assemble_document(meta: dict[str, Any], body: str) -> str:
    yaml_text = dump_frontmatter(meta, "\n")
    if not body.endswith("\n"):
        body += "\n"
    return f"---\n{yaml_text}---\n\n{body}"


def common_variables(project_name: str, version: str, foundation_root: str, clock: Clock) -> dict[str, str]:
    return {
        "project.name": project_name,
        "foundation.version": version,
        "foundation.root": foundation_root,
        "date": clock.date(),
    }


def render_project_overview(discovery: DiscoveryResult, clock: Clock) -> str:
    status = "partial" if discovery.has_structure else "pending"
    confidence = discovery.confidence if discovery.has_structure else "low"
    sources = sorted(
        {
            *(finding.path for finding in discovery.manifests),
            *discovery.config_evidence.formatter,
            *discovery.config_evidence.linter,
            *discovery.config_evidence.typechecker,
            *discovery.config_evidence.ci,
        }
    )
    meta: dict[str, Any] = {
        "status": status,
        "confidence": confidence,
        "updated": clock.date(),
        "sources": sources,
    }
    named_manifest = next((f for f in discovery.manifests if f.name), None)
    name_source = named_manifest.path if named_manifest else "directory name"
    lines: list[str] = [
        "# Project Overview",
        "",
        "> Seeded by LOAM from deterministic discovery. Review and complete with "
        "evidence-backed information; never treat assumptions as facts.",
        "",
        "## Identity",
        "",
        f"- Name: `{discovery.project_name}` (source: `{name_source}`)",
    ]
    if discovery.description:
        desc_source = next(
            (f.path for f in discovery.manifests if f.description),
            "manifest",
        )
        lines.append(f"- Description: {discovery.description} (source: `{desc_source}`)")
    else:
        lines.append("- Description: Not discovered yet.")
    lines.extend(["", "## Detected Ecosystems", ""])
    if discovery.ecosystems:
        for ecosystem in discovery.ecosystems:
            evidence = ", ".join(f"`{item}`" for item in ecosystem.evidence)
            lines.append(
                f"- `{ecosystem.id}` (confidence: {ecosystem.confidence}; evidence: {evidence})"
            )
    else:
        lines.append("- No ecosystem manifests detected.")
    lines.extend(["", "## Repository Layout (Detected Paths)", ""])
    lines.append(
        "- Source: "
        + (", ".join(f"`{p}`" for p in discovery.paths.source) or "not detected")
    )
    lines.append(
        "- Tests: " + (", ".join(f"`{p}`" for p in discovery.paths.tests) or "not detected")
    )
    lines.append(
        "- Docs: " + (", ".join(f"`{p}`" for p in discovery.paths.docs) or "not detected")
    )
    lines.extend(["", "## Tooling Signals", ""])
    tooling = discovery.config_evidence
    lines.append(
        "- Formatter: " + (", ".join(f"`{p}`" for p in tooling.formatter) or "not detected")
    )
    lines.append("- Linter: " + (", ".join(f"`{p}`" for p in tooling.linter) or "not detected"))
    lines.append(
        "- Type checker: "
        + (", ".join(f"`{p}`" for p in tooling.typechecker) or "not detected")
    )
    lines.append("- CI: " + (", ".join(f"`{p}`" for p in tooling.ci) or "not detected"))
    lines.append(f"- EditorConfig: {'yes' if tooling.editorconfig else 'no'}")
    lines.extend(
        [
            "",
            "## Pending Investigation",
            "",
            "The following areas cannot be established from repository structure alone:",
            "",
            *(f"- {area}" for area in discovery.pending),
            "",
        ]
    )
    return assemble_document(meta, "\n".join(lines))


def render_conventions(discovery: DiscoveryResult, clock: Clock) -> str:
    evidence = discovery.config_evidence
    has_tool_signals = bool(
        evidence.formatter
        or evidence.linter
        or evidence.typechecker
        or evidence.ci
        or evidence.editorconfig
    )
    status = "partial" if has_tool_signals else "pending"
    sources = sorted(
        [
            *evidence.formatter,
            *evidence.linter,
            *evidence.typechecker,
            *evidence.ci,
            *([".editorconfig"] if evidence.editorconfig else []),
        ]
    )
    meta: dict[str, Any] = {
        "status": status,
        "confidence": "medium" if has_tool_signals else "low",
        "updated": clock.date(),
        "sources": sources,
    }
    lines: list[str] = [
        "# Coding Conventions",
        "",
        "> Tooling signals below are file-presence evidence only. Document actual "
        "naming, structure, error-handling, and testing conventions with sources.",
        "",
        "## Detected Tooling Signals",
        "",
    ]
    if has_tool_signals:
        lines.append("- Formatter: " + (", ".join(f"`{p}`" for p in evidence.formatter) or "none"))
        lines.append("- Linter: " + (", ".join(f"`{p}`" for p in evidence.linter) or "none"))
        lines.append(
            "- Type checker: " + (", ".join(f"`{p}`" for p in evidence.typechecker) or "none")
        )
        lines.append("- CI: " + (", ".join(f"`{p}`" for p in evidence.ci) or "none"))
        lines.append(f"- EditorConfig: {'present' if evidence.editorconfig else 'absent'}")
    else:
        lines.append("- No tooling configuration signals detected.")
    lines.extend(
        [
            "",
            "## Conventions To Document",
            "",
            "- Naming and file organization",
            "- Error handling and logging patterns",
            "- Testing patterns and where tests live",
            "- Commit and review conventions",
            "",
        ]
    )
    return assemble_document(meta, "\n".join(lines))


def render_project_config(discovery: DiscoveryResult, clock: Clock) -> ProjectConfig:
    return ProjectConfig(
        project=ProjectInfo(name=discovery.project_name, description=discovery.description),
        paths=ProjectPaths(
            manifests=sorted(finding.path for finding in discovery.manifests),
            source=sorted(discovery.paths.source),
            tests=sorted(discovery.paths.tests),
            docs=sorted(discovery.paths.docs),
        ),
        discovery=DiscoveryStatus(
            status="partial" if discovery.has_structure else "pending",
            confidence=discovery.confidence,
            completedAt=clock.timestamp(),
        ),
        verification=ProjectVerification(configured=False),
    )


def render_checks_yaml(discovery: DiscoveryResult) -> str:
    base = {
        "schemaVersion": 1,
        "defaults": {"timeoutMs": 300000},
        "checks": [],
    }
    text = str(yaml.safe_dump(base, sort_keys=False, allow_unicode=True))
    candidates = collect_check_candidates(discovery)
    if candidates:
        lines = [
            "",
            "# Detected command candidates (disabled until validated by the developer):",
        ]
        for candidate in candidates:
            lines.append("#")
            label = f": {candidate.label}" if candidate.label else ""
            lines.append(f"# Candidate from {candidate.source}{label}")
            lines.append(f"# - id: {candidate.id}")
            lines.append(f"#   name: {candidate.name}")
            lines.append(f"#   level: {candidate.level}")
            lines.append(f"#   command: {json.dumps(candidate.command)}")
            lines.append("#   enabled: false")
            if candidate.applies_to:
                lines.append("#   appliesTo:")
                for pattern in candidate.applies_to:
                    lines.append(f"#     - {json.dumps(pattern)}")
        text = text + "\n".join(lines) + "\n"
    return text
