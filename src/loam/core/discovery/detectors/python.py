from __future__ import annotations

import tomllib
from pathlib import Path

from loam.core.discovery.detectors.base import DetectorOutput
from loam.core.discovery.types import EcosystemFinding, Fact, ManifestFinding


def detect(manifest_path: Path, rel_path: str) -> DetectorOutput:
    name: str | None = None
    description: str | None = None
    if manifest_path.name == "pyproject.toml":
        try:
            data = tomllib.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, tomllib.TOMLDecodeError):
            data = {}
        project = data.get("project") if isinstance(data, dict) else None
        if isinstance(project, dict):
            raw_name = project.get("name")
            raw_desc = project.get("description")
            if isinstance(raw_name, str):
                name = raw_name
            if isinstance(raw_desc, str):
                description = raw_desc

    facts: list[Fact] = []
    if name:
        facts.append(Fact(key="project.name", value=name, source=rel_path, confidence="high"))
    if description:
        facts.append(
            Fact(key="project.description", value=description, source=rel_path, confidence="high")
        )
    ecosystems = [
        EcosystemFinding(
            id="python",
            confidence="high" if manifest_path.name == "pyproject.toml" else "medium",
            evidence=[rel_path],
        )
    ]
    return DetectorOutput(
        finding=ManifestFinding(
            path=rel_path,
            ecosystem="python",
            name=name,
            description=description,
        ),
        facts=facts,
        ecosystems=ecosystems,
    )
