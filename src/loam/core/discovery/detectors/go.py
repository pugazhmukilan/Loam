from __future__ import annotations

import re
from pathlib import Path

from loam.core.discovery.detectors.base import DetectorOutput
from loam.core.discovery.types import EcosystemFinding, Fact, ManifestFinding

_MODULE_RE = re.compile(r"^module\s+(\S+)", re.MULTILINE)


def detect(manifest_path: Path, rel_path: str) -> DetectorOutput:
    try:
        text = manifest_path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        text = ""
    match = _MODULE_RE.search(text)
    name = match.group(1) if match else None
    facts: list[Fact] = []
    if name:
        facts.append(Fact(key="project.name", value=name, source=rel_path, confidence="high"))
    return DetectorOutput(
        finding=ManifestFinding(path=rel_path, ecosystem="go", name=name),
        facts=facts,
        ecosystems=[EcosystemFinding(id="go", confidence="high", evidence=[rel_path])],
    )
