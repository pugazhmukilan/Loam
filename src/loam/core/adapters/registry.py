from __future__ import annotations

from loam.core import layout
from loam.core.errors import LoamError

ALL_AGENTS: tuple[str, ...] = ("claude", "codex", "copilot", "opencode")
NON_CLAUDE_AGENTS: tuple[str, ...] = ("codex", "copilot", "opencode")

ENTRYPOINTS: dict[str, str] = {
    "claude": layout.CLAUDE_FILE,
    "copilot": layout.COPILOT_FILE,
}

ENTRY_BLOCK_TEMPLATES: dict[str, str] = {
    "claude": "adapters/claude-block.md.tpl",
    "copilot": "adapters/copilot-block.md.tpl",
}


def parse_agents_option(raw: str | None) -> list[str]:
    if raw is None or raw.strip().lower() == "all":
        return list(ALL_AGENTS)
    names: list[str] = []
    for part in raw.split(","):
        name = part.strip().lower()
        if not name:
            continue
        if name not in ALL_AGENTS:
            raise LoamError(
                "AGENT_INVALID",
                f"Unknown agent adapter: {name}",
                hint="Use a comma list of: claude, codex, copilot, opencode (or 'all').",
            )
        if name not in names:
            names.append(name)
    if not names:
        raise LoamError(
            "AGENT_INVALID",
            "No agent adapters selected.",
            hint="Use a comma list of: claude, codex, copilot, opencode (or 'all').",
        )
    return names


def enabled_skill_roots(enabled: list[str]) -> dict[str, str]:
    roots: dict[str, str] = {}
    if any(agent in enabled for agent in NON_CLAUDE_AGENTS):
        roots["agents"] = layout.AGENTS_SKILLS_ROOT
    if "claude" in enabled:
        roots["claude"] = layout.CLAUDE_SKILLS_ROOT
    return roots


def entrypoints_for(enabled: list[str]) -> dict[str, str]:
    return {
        agent: target
        for agent, target in ENTRYPOINTS.items()
        if agent in enabled
    }
