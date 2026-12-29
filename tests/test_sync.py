from __future__ import annotations

import shutil
from pathlib import Path

import yaml
from conftest import invoke_json

SKILL_NAME = "debugging"


def test_sync_in_sync_after_init(initialized: Path) -> None:
    code, payload = invoke_json(initialized, "sync", "--check")
    assert code == 0
    assert payload["data"]["pending"] is False
    assert len(payload["data"]["inSync"]) == 11
    assert payload["data"]["skillActions"] == []
    assert payload["data"]["entryActions"] == []

    human = invoke_json(initialized, "sync", "--check", "--json")
    assert human[1]["data"]["check"] is True


def test_sync_propagates_edit_and_updates_baseline(initialized: Path) -> None:
    agents_skill = initialized / ".agents/skills" / SKILL_NAME / "SKILL.md"
    claude_skill = initialized / ".claude/skills" / SKILL_NAME / "SKILL.md"
    agents_skill.write_text(agents_skill.read_text(encoding="utf-8") + "\nAgent edit.\n", encoding="utf-8")

    code, payload = invoke_json(initialized, "sync", "--check")
    assert code == 1
    assert payload["data"]["pending"] is True
    assert payload["data"]["skillActions"][0]["kind"] == "copy"
    assert payload["data"]["skillActions"][0]["source"] == "agents"
    assert "Agent edit." not in claude_skill.read_text(encoding="utf-8")

    code, payload = invoke_json(initialized, "sync")
    assert code == 0
    assert payload["data"]["changed"] is True
    assert "Agent edit." in claude_skill.read_text(encoding="utf-8")

    code, payload = invoke_json(initialized, "sync", "--check")
    assert code == 0
    assert payload["data"]["pending"] is False
    code, check_payload = invoke_json(initialized, "check")
    assert code == 0
    assert check_payload["data"]["status"] == "passed"


def test_sync_conflict_and_prefer_resolution(initialized: Path) -> None:
    agents_skill = initialized / ".agents/skills" / SKILL_NAME / "SKILL.md"
    claude_skill = initialized / ".claude/skills" / SKILL_NAME / "SKILL.md"
    agents_skill.write_text(agents_skill.read_text(encoding="utf-8") + "\nAgents change.\n", encoding="utf-8")
    claude_skill.write_text(claude_skill.read_text(encoding="utf-8") + "\nClaude change.\n", encoding="utf-8")
    agents_before = agents_skill.read_text(encoding="utf-8")
    claude_before = claude_skill.read_text(encoding="utf-8")

    code, payload = invoke_json(initialized, "sync", "--check")
    assert code == 1
    assert payload["data"]["conflicts"]
    assert agents_skill.read_text(encoding="utf-8") == agents_before
    assert claude_skill.read_text(encoding="utf-8") == claude_before

    code, payload = invoke_json(initialized, "sync")
    assert code == 1
    assert payload["ok"] is False
    assert payload["data"]["conflicts"]
    assert agents_skill.read_text(encoding="utf-8") == agents_before
    assert claude_skill.read_text(encoding="utf-8") == claude_before

    code, payload = invoke_json(initialized, "sync", "--prefer", "claude")
    assert code == 0
    assert payload["data"]["conflicts"] == []
    assert agents_skill.read_text(encoding="utf-8") == claude_before
    assert claude_skill.read_text(encoding="utf-8") == claude_before
    code, payload = invoke_json(initialized, "sync", "--check")
    assert code == 0


def test_sync_propagates_deletion_and_new_skill(initialized: Path) -> None:
    new_skill = initialized / ".agents/skills/new-skill"
    new_skill.mkdir()
    (new_skill / "SKILL.md").write_text(
        "---\nname: new-skill\ndescription: A new skill used to test synchronization across roots.\n---\n\n# New Skill\n",
        encoding="utf-8",
    )
    code, payload = invoke_json(initialized, "sync")
    assert code == 0
    assert (initialized / ".claude/skills/new-skill/SKILL.md").is_file()
    foundation = yaml.safe_load(
        (initialized / ".loam/config/foundation.yaml").read_text(encoding="utf-8")
    )
    assert any(
        entry["name"] == "new-skill" for entry in foundation["adapters"]["skills"]["synced"]
    )

    claude_skill = initialized / ".claude/skills/new-skill"
    shutil.rmtree(claude_skill)
    code, payload = invoke_json(initialized, "sync")
    assert code == 0
    assert not new_skill.exists()
    assert any(
        action["kind"] in {"delete", "drop"} for action in payload["data"]["skillActions"]
    )
    code, payload = invoke_json(initialized, "check")
    assert code == 0
    assert payload["data"]["status"] == "passed"


def test_sync_refreshes_entry_blocks_without_touching_user_text(initialized: Path) -> None:
    claude = initialized / "CLAUDE.md"
    claude.write_text("# My own notes\n\nKeep this line.\n", encoding="utf-8")
    code, payload = invoke_json(initialized, "sync", "--check")
    assert code == 1
    actions = payload["data"]["entryActions"]
    assert any(action["agent"] == "claude" and action["path"] == "CLAUDE.md" for action in actions)

    code, payload = invoke_json(initialized, "sync")
    assert code == 0
    text = claude.read_text(encoding="utf-8")
    assert "Keep this line." in text
    assert "<!-- loam:begin -->" in text
    assert "@AGENTS.md" in text
    code, payload = invoke_json(initialized, "sync", "--check")
    assert code == 0


def test_single_skill_root_sync_is_noop_and_check_is_info(initialized: Path) -> None:
    shutil.rmtree(initialized)
    initialized.mkdir()
    code, payload = invoke_json(initialized, "init", "--agents", "codex")
    assert code == 0
    code, payload = invoke_json(initialized, "sync", "--check")
    assert code == 0
    assert payload["data"]["pending"] is False
    code, payload = invoke_json(initialized, "check")
    assert code == 0
    agent_category = next(
        item for item in payload["data"]["categories"] if item["name"] == "agent-integration"
    )
    assert any(finding["code"] == "AGENT_SINGLE_SKILL_ROOT" for finding in agent_category["findings"])
