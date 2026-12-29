from __future__ import annotations

from pathlib import Path

import yaml
from conftest import invoke, invoke_json

ALL_AGENTS = ["claude", "codex", "copilot", "opencode"]


def test_fresh_init_creates_valid_foundation(initialized: Path) -> None:
    root = initialized
    assert (root / "AGENTS.md").is_file()
    assert (root / "CLAUDE.md").is_file()
    assert (root / ".github" / "copilot-instructions.md").is_file()
    for rel in (
        ".loam/config/foundation.yaml",
        ".loam/config/project.yaml",
        ".loam/instructions/coding-standards.md",
        ".loam/context/project-overview.md",
        ".loam/state/current-state.md",
        ".loam/tasks/templates/task-default.md",
        ".loam/features/feature-index.md",
        ".loam/workflows/start-session.md",
        ".loam/verification/checks.yaml",
        ".loam/documentation/changelog.md",
    ):
        assert (root / rel).is_file(), rel
    assert len(list((root / ".agents/skills").glob("*/SKILL.md"))) == 11
    assert len(list((root / ".claude/skills").glob("*/SKILL.md"))) == 11

    foundation = yaml.safe_load(
        (root / ".loam/config/foundation.yaml").read_text(encoding="utf-8")
    )
    assert foundation["adapters"]["enabled"] == ALL_AGENTS
    assert foundation["adapters"]["skills"]["roots"] == {
        "agents": ".agents/skills",
        "claude": ".claude/skills",
    }
    assert len(foundation["adapters"]["skills"]["synced"]) == 11
    assert len(foundation["assets"]) > 30

    claude = (root / "CLAUDE.md").read_text(encoding="utf-8")
    assert "<!-- loam:begin -->" in claude
    assert "@AGENTS.md" in claude
    assert "<!-- loam:end -->" in claude


def test_init_human_summary_matches_contract(initialized: Path) -> None:
    fresh = initialized.parent / "fresh-output"
    fresh.mkdir()
    result = invoke(fresh, "init")
    assert result.exit_code == 0
    assert "loam init" in result.output
    assert "Scanning project" in result.output
    assert "Creating foundation" in result.output
    for module in (
        "config",
        "instructions",
        "context",
        "tasks",
        "features",
        "workflows",
        "verification",
        "reports",
        "skills",
    ):
        assert module in result.output
    assert "Discovery" in result.output
    assert "Foundation ready in" in result.output
    assert "Next    loam status" in result.output
    assert "Status: Initialized" not in result.output


def test_init_dry_run_writes_nothing(project: Path) -> None:
    code, payload = invoke_json(project, "init", "--dry-run")
    assert code == 0
    assert payload["ok"] is True
    assert payload["data"]["dryRun"] is True
    assert payload["data"]["reportPath"] is None
    assert ".loam/config/project.yaml" in payload["data"]["created"]
    assert not (project / ".loam").exists()
    assert not (project / "AGENTS.md").exists()


def test_init_agents_subset_controls_roots_and_entrypoints(project: Path) -> None:
    code, payload = invoke_json(project, "init", "--agents", "claude,codex")
    assert code == 0
    assert payload["data"]["enabledAgents"] == ["claude", "codex"]
    assert payload["data"]["skillRoots"] == {
        "agents": ".agents/skills",
        "claude": ".claude/skills",
    }
    assert (project / "CLAUDE.md").is_file()
    assert not (project / ".github/copilot-instructions.md").exists()
    assert (project / ".agents/skills/verification/SKILL.md").is_file()
    assert (project / ".claude/skills/verification/SKILL.md").is_file()


def test_init_non_claude_single_root(project: Path) -> None:
    code, payload = invoke_json(project, "init", "--agents", "codex", "--json")
    assert code == 0
    assert payload["data"]["skillRoots"] == {"agents": ".agents/skills"}
    assert (project / ".agents/skills").is_dir()
    assert not (project / ".claude").exists()
    assert not (project / "CLAUDE.md").exists()
    assert not (project / ".github/copilot-instructions.md").exists()


def test_init_invalid_agents_returns_usage_error(project: Path) -> None:
    code, payload = invoke_json(project, "init", "--agents", "claude,bogus")
    assert code == 2
    assert payload["ok"] is False
    assert payload["errors"][0]["code"] == "AGENT_INVALID"
    assert not (project / ".loam").exists()


def test_init_existing_agents_conflict_then_merge(project: Path) -> None:
    agents = project / "AGENTS.md"
    agents.write_text("# My project rules\n\nKeep this.\n", encoding="utf-8")

    code, payload = invoke_json(project, "init")
    assert code == 1
    assert payload["data"]["conflicts"][0]["path"] == "AGENTS.md"
    assert payload["errors"][0]["code"] == "INIT_CONFLICT"
    assert agents.read_text(encoding="utf-8").startswith("# My project rules")

    code, payload = invoke_json(project, "init", "--merge-agents")
    assert code == 0
    assert payload["data"]["conflicts"] == []
    assert "AGENTS.md" in payload["data"]["updated"]
    merged = agents.read_text(encoding="utf-8")
    assert "Keep this." in merged
    assert "<!-- loam:begin -->" in merged
    assert "<!-- loam:end -->" in merged


def test_init_reconcile_restores_missing_files_without_overwriting(project: Path) -> None:
    assert invoke(project, "init").exit_code == 0
    coding = project / ".loam/instructions/coding-standards.md"
    coding.write_text("# Custom standards\n", encoding="utf-8")
    target = project / ".loam/context/glossary.md"
    target.unlink()

    code, payload = invoke_json(project, "init")
    assert code == 0
    assert payload["data"]["mode"] == "reconcile"
    assert ".loam/context/glossary.md" in payload["data"]["created"]
    assert ".loam/instructions/coding-standards.md" in payload["data"]["preserved"]
    assert target.is_file()
    assert coding.read_text(encoding="utf-8") == "# Custom standards\n"
