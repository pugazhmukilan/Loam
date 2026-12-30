from __future__ import annotations

from pathlib import Path

import yaml
from conftest import invoke, invoke_json


def _write_checks(root: Path) -> None:
    (root / ".loam/verification/checks.yaml").write_text(
        yaml.safe_dump(
            {
                "schemaVersion": 1,
                "defaults": {"timeoutMs": 5000},
                "checks": [
                    {
                        "id": "smoke",
                        "name": "Smoke",
                        "level": "unit-testing",
                        "description": "Echo",
                        "command": "echo ok",
                        "enabled": True,
                    }
                ],
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )


def test_status_json_includes_locations_and_next(initialized: Path) -> None:
    code, payload = invoke_json(initialized, "status")
    assert code == 0
    data = payload["data"]
    assert data["project"]["path"] == ".loam/config/project.yaml"
    assert data["foundation"]["path"] == ".loam/config/foundation.yaml"
    entrypoints = {item["path"] for item in data["agents"]["entrypoints"]}
    assert {
        "AGENTS.md",
        "CLAUDE.md",
        ".github/copilot-instructions.md",
    } <= entrypoints
    document = data["discovery"]["documents"][0]
    assert document["path"] == f".loam/context/{document['file']}"
    assert data["tasks"]["path"] == ".loam/tasks"
    assert data["tasks"]["templatesPath"] == ".loam/tasks/templates"
    assert data["features"]["path"] == ".loam/features"
    assert data["features"]["indexPath"] == ".loam/features/feature-index.md"
    assert data["features"]["mapsPath"] == ".loam/features/maps"
    assert data["verification"]["checksPath"] == ".loam/verification/checks.yaml"
    assert data["verification"]["strategyPath"] == ".loam/verification/strategy.md"
    assert data["verification"]["reportsPath"] == ".loam/verification/reports"
    assert data["integrity"]["reportsPath"] == ".loam/reports/validation"
    assert data["current"]["statePath"] == ".loam/state/current-state.md"
    assert data["current"]["handoffsPath"] == ".loam/state/handoffs"
    assert data["reports"]["directories"] == {
        "initialization": ".loam/reports/initialization",
        "verification": ".loam/verification/reports",
        "validation": ".loam/reports/validation",
    }
    assert data["next"] == {
        "command": "loam task list",
        "path": ".loam/tasks",
    }


def test_task_json_includes_template_and_feature_locations(initialized: Path) -> None:
    features = initialized / ".loam/features"
    (features / "feature-index.md").write_text(
        "# Feature Index\n\n| ID | Name | Status | Map |\n| --- | --- | --- | --- |\n"
        "| FEAT-001 | Auth | current | [Auth](maps/FEAT-001.md) |\n",
        encoding="utf-8",
    )
    (features / "maps/FEAT-001.md").write_text(
        "---\nid: FEAT-001\nname: Auth\nstatus: current\nupdated: '2026-12-29'\n---\n\n# Auth\n",
        encoding="utf-8",
    )

    code, payload = invoke_json(
        initialized,
        "task",
        "create",
        "--title",
        "Auth work",
        "--feature",
        "FEAT-001",
        "--feature",
        "FEAT-999",
    )
    assert code == 0
    data = payload["data"]
    assert data["path"] == ".loam/tasks/backlog/TASK-001.md"
    assert data["template"] == "default"
    assert data["templatePath"] == ".loam/tasks/templates/task-default.md"
    assert data["featureIndexPath"] == ".loam/features/feature-index.md"
    assert data["checksPath"] == ".loam/verification/checks.yaml"
    assert data["featurePaths"] == [
        {
            "id": "FEAT-001",
            "path": ".loam/features/maps/FEAT-001.md",
            "exists": True,
            "inIndex": True,
        },
        {
            "id": "FEAT-999",
            "path": ".loam/features/maps/FEAT-999.md",
            "exists": False,
            "inIndex": False,
        },
    ]
    assert data["next"] == {
        "command": "loam task update TASK-001 --status active",
        "path": ".loam/tasks/backlog/TASK-001.md",
    }

    code, payload = invoke_json(initialized, "task", "create", "--title", "Light", "--light")
    assert code == 0
    assert payload["data"]["template"] == "light"
    assert payload["data"]["templatePath"] == ".loam/tasks/templates/task-light.md"

    code, payload = invoke_json(initialized, "task", "show", "TASK-001")
    assert code == 0
    shown = payload["data"]
    assert shown["path"] == ".loam/tasks/backlog/TASK-001.md"
    assert shown["templatePath"] == ".loam/tasks/templates/task-default.md"
    assert shown["featurePaths"][0]["id"] == "FEAT-001"
    assert shown["meta"]["id"] == "TASK-001"
    assert shown["body"]
    assert shown["next"]["command"] == "loam task update TASK-001 --status active"

    code, payload = invoke_json(
        initialized, "task", "update", "TASK-001", "--status", "active"
    )
    assert code == 0
    updated = payload["data"]
    assert updated["path"] == ".loam/tasks/active/TASK-001.md"
    assert updated["next"] == {
        "command": "loam verify --task TASK-001",
        "path": ".loam/verification/checks.yaml",
    }
    assert updated["previous"]["path"] == ".loam/tasks/backlog/TASK-001.md"
    assert (
        updated["previous"]["templatePath"]
        == ".loam/tasks/templates/task-default.md"
    )


def test_verify_and_check_json_include_locations(initialized: Path) -> None:
    code, payload = invoke_json(initialized, "verify")
    assert code == 2
    assert payload["errors"][0]["code"] == "NO_CHECKS_ENABLED"
    assert payload["errors"][0]["path"] == ".loam/verification/checks.yaml"

    _write_checks(initialized)
    code, payload = invoke_json(initialized, "task", "create", "--title", "Verify me")
    assert code == 0
    assert payload["data"]["id"] == "TASK-001"

    code, payload = invoke_json(initialized, "verify", "--task", "TASK-001")
    assert code == 0
    data = payload["data"]
    assert data["checksPath"] == ".loam/verification/checks.yaml"
    assert data["reportsPath"] == ".loam/verification/reports"
    assert data["taskPath"] == ".loam/tasks/backlog/TASK-001.md"
    assert data["reportPath"].startswith(".loam/verification/reports/verify-")
    assert data["results"][0]["definitionPath"] == ".loam/verification/checks.yaml"

    code, payload = invoke_json(initialized, "check")
    assert code == 0
    check_data = payload["data"]
    assert check_data["reportPath"].startswith(".loam/reports/validation/check-")
    assert check_data["next"] == {
        "command": "loam verify",
        "path": ".loam/verification/checks.yaml",
    }
    for category in check_data["categories"]:
        for finding in category["findings"]:
            assert finding.get("path"), finding

    code, payload = invoke_json(initialized, "status")
    assert code == 0
    assert payload["data"]["next"] == {
        "command": "loam task list",
        "path": ".loam/tasks",
    }


def test_status_next_matches_human_ui(initialized: Path) -> None:
    code, payload = invoke_json(initialized, "task", "create", "--title", "Blocked work")
    assert code == 0
    code, payload = invoke_json(
        initialized, "task", "update", "TASK-001", "--status", "blocked"
    )
    assert code == 0

    code, payload = invoke_json(initialized, "status")
    assert code == 0
    assert payload["data"]["next"] == {
        "command": "loam task list --status blocked",
        "path": ".loam/tasks/active",
    }
    human = invoke(initialized, "status")
    assert human.exit_code == 0
    assert "loam task list --status blocked" in human.output


def test_failed_check_and_malformed_task_report_paths(initialized: Path) -> None:
    malformed = initialized / ".loam/tasks/backlog/TASK-001.md"
    malformed.write_text("---\nid: [broken\n---\n\n# Broken\n", encoding="utf-8")

    code, payload = invoke_json(initialized, "check")
    assert code == 1
    data = payload["data"]
    assert data["next"] == {"command": "loam check", "path": data["reportPath"]}
    task_category = next(
        item for item in data["categories"] if item["name"] == "task-documents"
    )
    finding = next(
        item
        for item in task_category["findings"]
        if item["code"] == "TASK_FRONTMATTER_INVALID"
    )
    assert finding["path"] == ".loam/tasks/backlog/TASK-001.md"

    code, payload = invoke_json(initialized, "task", "list")
    assert code == 0
    assert payload["data"] == []

    code, payload = invoke_json(initialized, "task", "show", "TASK-001")
    assert code == 2
    assert payload["errors"][0]["code"] == "TASK_NOT_FOUND"

    code, payload = invoke_json(initialized, "task", "create", "--title", "Next task")
    assert code == 0
    assert payload["data"]["id"] == "TASK-002"


def test_sync_json_includes_skill_paths(initialized: Path) -> None:
    code, payload = invoke_json(initialized, "sync", "--check")
    assert code == 0
    data = payload["data"]
    assert data["foundationPath"] == ".loam/config/foundation.yaml"
    assert data["skillRoots"] == {
        "agents": ".agents/skills",
        "claude": ".claude/skills",
    }
    assert data["inSyncPaths"]["debugging"] == {
        "agents": ".agents/skills/debugging",
        "claude": ".claude/skills/debugging",
    }
    assert data["skillActions"] == []

    agents_skill = initialized / ".agents/skills/debugging/SKILL.md"
    agents_skill.write_text(
        agents_skill.read_text(encoding="utf-8") + "\nAgent edit.\n", encoding="utf-8"
    )
    code, payload = invoke_json(initialized, "sync", "--check")
    assert code == 1
    action = payload["data"]["skillActions"][0]
    assert action["kind"] == "copy"
    assert action["sourcePath"] == ".agents/skills/debugging"
    assert action["targetPath"] == ".claude/skills/debugging"
    assert action["paths"] == {
        "agents": ".agents/skills/debugging",
        "claude": ".claude/skills/debugging",
    }

    claude_skill = initialized / ".claude/skills/debugging/SKILL.md"
    claude_skill.write_text(
        claude_skill.read_text(encoding="utf-8") + "\nClaude edit.\n", encoding="utf-8"
    )
    code, payload = invoke_json(initialized, "sync", "--check")
    assert code == 1
    conflict = payload["data"]["conflicts"][0]
    assert conflict["paths"] == {
        "agents": ".agents/skills/debugging",
        "claude": ".claude/skills/debugging",
    }


def test_init_conflict_errors_include_path(project: Path) -> None:
    (project / "AGENTS.md").write_text("# Existing project instructions\n", encoding="utf-8")
    code, payload = invoke_json(project, "init")
    assert code == 1
    data = payload["data"]
    assert data["foundationPath"] == ".loam/config/foundation.yaml"
    assert ".loam/config" in data["directories"]
    assert [item["path"] for item in data["conflicts"]] == ["AGENTS.md"]
    assert payload["errors"][0]["code"] == "INIT_CONFLICT"
    assert payload["errors"][0]["path"] == "AGENTS.md"


def test_init_ignores_same_named_files_outside_foundation(project: Path) -> None:
    (project / "config").mkdir()
    (project / "config/project.yaml").write_text("user: true\n", encoding="utf-8")
    (project / "TASK-001.md").write_text(
        "---\nid: TASK-001\n---\n", encoding="utf-8"
    )
    code, payload = invoke_json(project, "init")
    assert code == 0
    assert ".loam/config/project.yaml" in payload["data"]["created"]
    assert (project / ".loam/config/project.yaml").is_file()
    assert (project / "config/project.yaml").read_text(encoding="utf-8") == "user: true\n"
    assert (project / "TASK-001.md").read_text(encoding="utf-8") == (
        "---\nid: TASK-001\n---\n"
    )


def test_init_resume_preserves_different_foundation_format(project: Path) -> None:
    instructions = project / ".loam/instructions"
    instructions.mkdir(parents=True)
    custom = instructions / "coding-standards.md"
    custom.write_text("# My custom rules\n", encoding="utf-8")
    code, payload = invoke_json(project, "init")
    assert code == 0
    data = payload["data"]
    assert data["mode"] == "resume"
    assert ".loam/instructions/coding-standards.md" in data["preserved"]
    assert custom.read_text(encoding="utf-8") == "# My custom rules\n"
