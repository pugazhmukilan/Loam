from __future__ import annotations

import subprocess
from pathlib import Path

from loam.core.adapters.detect import detect_agent_artifacts
from loam.core.discovery.detectors import MANIFEST_DETECTORS, generic, python
from loam.core.discovery.detectors.base import DetectorOutput
from loam.core.discovery.types import (
    Confidence,
    ConfigEvidence,
    DiscoveryResult,
    EcosystemFinding,
    Fact,
    GitInfo,
    ManifestFinding,
    PathFindings,
    ScriptCandidate,
)

_SOURCE_CANDIDATES = ("src", "app", "lib", "packages", "cmd", "internal")
_TEST_CANDIDATES = ("test", "tests", "spec", "specs", "__tests__", "e2e")
_WORKSPACE_DIRS = ("packages", "apps", "services", "libs")
_PYTHON_EXTRA_MARKERS = ("requirements.txt", "setup.py", "setup.cfg")

_FORMATTER_MARKERS = (
    ".prettierrc",
    ".prettierrc.json",
    ".prettierrc.js",
    "prettier.config.js",
    "prettier.config.cjs",
    "ruff.toml",
    ".ruff.toml",
    ".rustfmt.toml",
    ".clang-format",
)
_LINTER_MARKERS = (
    ".eslintrc",
    ".eslintrc.json",
    ".eslintrc.js",
    "eslint.config.js",
    "eslint.config.mjs",
    "ruff.toml",
    ".ruff.toml",
    ".flake8",
    ".pylintrc",
    ".golangci.yml",
    "clippy.toml",
    "analysis_options.yaml",
)
_TYPECHECKER_MARKERS = (
    "tsconfig.json",
    "mypy.ini",
    ".mypy.ini",
    "pyrightconfig.json",
)
_CI_MARKERS = (
    ".github/workflows",
    ".gitlab-ci.yml",
    ".circleci",
    "azure-pipelines.yml",
    "Jenkinsfile",
)

_PENDING_AREAS = (
    "architecture",
    "domain model",
    "runtime behavior",
    "deployment",
    "testing strategy",
)

_CONFIDENCE_ORDER = {"low": 0, "medium": 1, "high": 2}


def _existing(root: Path, markers: tuple[str, ...]) -> list[str]:
    found: list[str] = []
    for marker in markers:
        path = root / marker
        if path.exists():
            found.append(marker)
    return sorted(found)


def _git_info(root: Path) -> GitInfo:
    if not (root / ".git").exists():
        return GitInfo(is_repo=False)
    branch: str | None = None
    try:
        completed = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
        )
        if completed.returncode == 0:
            branch = completed.stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        branch = None
    return GitInfo(is_repo=True, branch=branch)


def _detect_manifests(root: Path) -> tuple[list[DetectorOutput], list[ManifestFinding]]:
    outputs: list[DetectorOutput] = []
    findings: list[ManifestFinding] = []
    seen_paths: set[str] = set()

    def run_for(manifest: Path, rel: str) -> None:
        if rel in seen_paths:
            return
        seen_paths.add(rel)
        detector = MANIFEST_DETECTORS.get(manifest.name)
        if detector is not None:
            output = detector(manifest, rel)
            outputs.append(output)
            if output.finding is not None:
                findings.append(output.finding)

    for manifest_name in MANIFEST_DETECTORS:
        path = root / manifest_name
        if path.is_file():
            run_for(path, manifest_name)

    for marker in _PYTHON_EXTRA_MARKERS:
        path = root / marker
        if path.is_file() and "pyproject.toml" not in seen_paths:
            output = python.detect(path, marker)
            outputs.append(output)

    for workspace in _WORKSPACE_DIRS:
        ws_path = root / workspace
        if not ws_path.is_dir():
            continue
        for child in sorted(ws_path.iterdir()):
            if not child.is_dir():
                continue
            for manifest_name in MANIFEST_DETECTORS:
                manifest = child / manifest_name
                if manifest.is_file():
                    run_for(manifest, manifest.relative_to(root).as_posix())

    outputs.extend(generic.detect_generic(root))
    for output in outputs:
        if output.finding is not None and output.finding.path not in seen_paths:
            findings.append(output.finding)
            seen_paths.add(output.finding.path)
    return outputs, findings


def _merge_ecosystems(outputs: list[DetectorOutput]) -> list[EcosystemFinding]:
    merged: dict[str, EcosystemFinding] = {}
    for output in outputs:
        for finding in output.ecosystems:
            existing = merged.get(finding.id)
            if existing is None:
                merged[finding.id] = finding.model_copy(deep=True)
            else:
                for evidence in finding.evidence:
                    if evidence not in existing.evidence:
                        existing.evidence.append(evidence)
                if _CONFIDENCE_ORDER[finding.confidence] > _CONFIDENCE_ORDER[existing.confidence]:
                    existing.confidence = finding.confidence
    return [merged[key] for key in sorted(merged)]


def discover(root: Path) -> DiscoveryResult:
    root = root.resolve()
    outputs, findings = _detect_manifests(root)

    source = sorted(name for name in _SOURCE_CANDIDATES if (root / name).is_dir())
    tests = sorted(name for name in _TEST_CANDIDATES if (root / name).is_dir())
    docs: list[str] = []
    for pattern in ("README*", "CONTRIBUTING*"):
        for path in sorted(root.glob(pattern)):
            if path.is_file():
                docs.append(path.name)
    if (root / "docs").is_dir():
        docs.append("docs")
    docs = sorted(set(docs))

    config_evidence = ConfigEvidence(
        formatter=_existing(root, _FORMATTER_MARKERS),
        linter=_existing(root, _LINTER_MARKERS),
        typechecker=_existing(root, _TYPECHECKER_MARKERS),
        ci=_existing(root, _CI_MARKERS),
        editorconfig=(root / ".editorconfig").is_file(),
    )

    scripts: list[ScriptCandidate] = []
    facts: list[Fact] = []
    for output in outputs:
        scripts.extend(output.scripts)
        facts.extend(output.facts)

    existing_agents = detect_agent_artifacts(root)
    git_info = _git_info(root)

    findings_sorted = sorted(findings, key=lambda item: item.path)
    named = [item for item in findings_sorted if item.name]
    project_name = named[0].name if named and named[0].name else root.name
    description = next(
        (item.description for item in findings_sorted if item.description),
        None,
    )

    if not any(f.key == "project.name" for f in facts) and named:
        facts.append(
            Fact(key="project.name", value=project_name, source=named[0].path, confidence="medium")
        )
    if description and not any(f.key == "project.description" for f in facts):
        facts.append(
            Fact(
                key="project.description",
                value=description,
                source=next(item.path for item in findings_sorted if item.description),
                confidence="medium",
            )
        )

    if any(item.name for item in findings_sorted):
        confidence: Confidence = "high"
    elif findings_sorted:
        confidence = "medium"
    else:
        confidence = "low"

    has_structure = bool(
        findings_sorted
        or source
        or tests
        or docs
        or config_evidence.formatter
        or config_evidence.linter
        or config_evidence.typechecker
        or config_evidence.ci
        or config_evidence.editorconfig
        or scripts
    )

    return DiscoveryResult(
        project_name=project_name,
        description=description,
        manifests=findings_sorted,
        ecosystems=_merge_ecosystems(outputs),
        paths=PathFindings(source=source, tests=tests, docs=docs),
        config_evidence=config_evidence,
        scripts=scripts,
        git=git_info,
        existing_agent_files=existing_agents,
        existing_docs=docs,
        pending=list(_PENDING_AREAS),
        facts=facts,
        confidence=confidence,
        has_structure=has_structure,
    )
