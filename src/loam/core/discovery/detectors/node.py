from __future__ import annotations

import json
from pathlib import Path

from loam.core.discovery.detectors.base import DetectorOutput
from loam.core.discovery.types import EcosystemFinding, Fact, ManifestFinding, ScriptCandidate

_LEVEL_BY_KEY = {
    "format": "formatting",
    "format:check": "formatting",
    "lint": "linting",
    "lint:fix": "linting",
    "typecheck": "type-checking",
    "type-check": "type-checking",
    "tsc": "type-checking",
    "test": "unit-testing",
    "test:unit": "unit-testing",
    "test:integration": "integration-testing",
    "test:e2e": "e2e-testing",
    "e2e": "e2e-testing",
}


def suggested_level(name: str) -> str | None:
    lowered = name.strip().lower()
    if lowered in _LEVEL_BY_KEY:
        return _LEVEL_BY_KEY[lowered]
    if lowered.startswith("lint:"):
        return "linting"
    if lowered.startswith("test:"):
        suffix = lowered.split(":", 1)[1]
        return _LEVEL_BY_KEY.get(f"test:{suffix}")
    return None


def detect(manifest_path: Path, rel_path: str) -> DetectorOutput:
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return DetectorOutput(
            ecosystems=[
                EcosystemFinding(id="node", confidence="low", evidence=[rel_path])
            ]
        )
    if not isinstance(data, dict):
        data = {}
    name = data.get("name") if isinstance(data.get("name"), str) else None
    description = data.get("description") if isinstance(data.get("description"), str) else None
    finding = ManifestFinding(
        path=rel_path, ecosystem="node", name=name, description=description
    )
    facts: list[Fact] = []
    if name:
        facts.append(Fact(key="project.name", value=name, source=rel_path, confidence="high"))
    if description:
        facts.append(
            Fact(key="project.description", value=description, source=rel_path, confidence="high")
        )
    scripts: list[ScriptCandidate] = []
    raw_scripts = data.get("scripts")
    if isinstance(raw_scripts, dict):
        for script_name in sorted(raw_scripts):
            scripts.append(
                ScriptCandidate(
                    name=str(script_name),
                    command=f"npm run {script_name}",
                    source=rel_path,
                    suggested_level=suggested_level(str(script_name)),
                )
            )
    facts.append(
        Fact(key="ecosystem", value="node (package.json)", source=rel_path, confidence="high")
    )
    return DetectorOutput(
        finding=finding,
        scripts=scripts,
        facts=facts,
        ecosystems=[EcosystemFinding(id="node", confidence="high", evidence=[rel_path])],
    )
