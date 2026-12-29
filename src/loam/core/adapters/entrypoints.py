from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from loam.core.adapters import managed_block, registry
from loam.core.fs.safe_write import atomic_write_text, exclusive_write_text, read_text_exact
from loam.core.template.manifest import read_template


@dataclass
class EntryAction:
    agent: str
    path: str
    action: str  # created | updated | current | create | update


def entry_block_body(agent: str) -> str:
    return read_template(registry.ENTRY_BLOCK_TEMPLATES[agent])


def desired_entrypoint_text(agent: str, existing: str) -> str:
    merged = managed_block.upsert_block(existing, entry_block_body(agent))
    if not merged.endswith("\n"):
        merged += "\n"
    return merged


def entrypoint_plan(root: Path, agent: str) -> str:
    """Return 'create', 'update', or 'current' without writing."""
    rel = registry.ENTRYPOINTS[agent]
    path = root / rel
    existing = read_text_exact(path) if path.is_file() else ""
    desired = desired_entrypoint_text(agent, existing)
    if not path.is_file():
        return "create"
    if existing == desired:
        return "current"
    return "update"


def ensure_entrypoint(root: Path, agent: str) -> EntryAction:
    rel = registry.ENTRYPOINTS[agent]
    path = root / rel
    existing = read_text_exact(path) if path.is_file() else ""
    desired = desired_entrypoint_text(agent, existing)
    if not path.is_file():
        exclusive_write_text(path, desired)
        return EntryAction(agent, rel, "created")
    if existing == desired:
        return EntryAction(agent, rel, "current")
    atomic_write_text(path, desired)
    return EntryAction(agent, rel, "updated")


def entrypoint_block_ok(path: Path) -> bool:
    if not path.is_file():
        return False
    text = read_text_exact(path)
    body = managed_block.extract_block_body(text)
    return body is not None and "@AGENTS.md" in body
