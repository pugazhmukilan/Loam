from __future__ import annotations

from loam.core.discovery.detectors import generic, go, node, python, rust
from loam.core.discovery.detectors.base import DetectorOutput

MANIFEST_DETECTORS = {
    "package.json": node.detect,
    "pyproject.toml": python.detect,
    "Cargo.toml": rust.detect,
    "go.mod": go.detect,
}

__all__ = ["MANIFEST_DETECTORS", "DetectorOutput", "generic", "go", "node", "python", "rust"]
