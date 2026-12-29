from __future__ import annotations

from dataclasses import dataclass, field

from loam.core.discovery.types import EcosystemFinding, Fact, ManifestFinding, ScriptCandidate


@dataclass
class DetectorOutput:
    finding: ManifestFinding | None = None
    scripts: list[ScriptCandidate] = field(default_factory=list)
    facts: list[Fact] = field(default_factory=list)
    ecosystems: list[EcosystemFinding] = field(default_factory=list)
