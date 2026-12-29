from __future__ import annotations

import json
from pathlib import Path

from loam.core.discovery.detectors.base import DetectorOutput
from loam.core.discovery.types import EcosystemFinding, Fact, ManifestFinding

_GENERIC_MARKERS: tuple[tuple[str, str], ...] = (
    ("pom.xml", "java"),
    ("build.gradle", "java"),
    ("build.gradle.kts", "java"),
    ("Gemfile", "ruby"),
    ("composer.json", "php"),
    ("Makefile", "make"),
    ("Dockerfile", "docker"),
    ("docker-compose.yml", "docker"),
)


def detect_generic(root: Path) -> list[DetectorOutput]:
    outputs: list[DetectorOutput] = []
    evidence: list[str] = []
    name: str | None = None
    description: str | None = None
    for marker, ecosystem in _GENERIC_MARKERS:
        path = root / marker
        if not path.is_file():
            continue
        evidence.append(marker)
        if marker == "composer.json":
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                data = {}
            if isinstance(data, dict):
                if isinstance(data.get("name"), str):
                    name = data["name"]
                if isinstance(data.get("description"), str):
                    description = data["description"]
        outputs.append(
            DetectorOutput(
                finding=ManifestFinding(path=marker, ecosystem=ecosystem, name=name),
                ecosystems=[EcosystemFinding(id=ecosystem, confidence="medium", evidence=[marker])],
            )
        )
    csproj = sorted(path.name for path in root.glob("*.csproj"))
    for item in csproj:
        outputs.append(
            DetectorOutput(
                finding=ManifestFinding(path=item, ecosystem="dotnet"),
                ecosystems=[EcosystemFinding(id="dotnet", confidence="medium", evidence=[item])],
            )
        )
    if name:
        source = "composer.json"
        outputs.append(
            DetectorOutput(facts=[Fact(key="project.name", value=name, source=source, confidence="high")])
        )
    if description:
        outputs.append(
            DetectorOutput(
                facts=[
                    Fact(
                        key="project.description",
                        value=description,
                        source="composer.json",
                        confidence="high",
                    )
                ]
            )
        )
    return outputs
