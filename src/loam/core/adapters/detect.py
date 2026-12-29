from __future__ import annotations

from pathlib import Path

_CANDIDATES: tuple[str, ...] = (
    "AGENTS.md",
    "CLAUDE.md",
    "GEMINI.md",
    ".claude",
    ".agents",
    ".github/copilot-instructions.md",
    "opencode.json",
    ".opencode",
    ".codex",
    ".cursorrules",
    ".cursor/rules",
    ".windsurfrules",
    ".clinerules",
    ".roo/rules",
)


def detect_agent_artifacts(root: Path) -> list[str]:
    found: list[str] = []
    for candidate in _CANDIDATES:
        if (root / candidate).exists():
            found.append(candidate)
    return sorted(found)
