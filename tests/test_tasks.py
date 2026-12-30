from __future__ import annotations

from pathlib import Path

from conftest import invoke, invoke_json


def test_task_create_list_show_and_updates(initialized: Path) -> None:
    code, payload = invoke_json(initialized, "task", "create")
    assert code == 0
    first = payload["data"]
    assert first["id"] == "TASK-001"
    assert first["title"] == "Untitled Task"
    assert first["status"] == "backlog"
    assert first["priority"] == "medium"
    assert first["path"] == ".loam/tasks/backlog/TASK-001.md"
    assert first["warnings"]
    assert "Requirement" in first["sections"]
    assert "Completion & Handoff" in first["sections"]
    assert first["nextStep"]

    text = (initialized / first["path"]).read_text(encoding="utf-8")
    assert "id: TASK-001" in text
    assert "## Verification Evidence" in text

    code, payload = invoke_json(
        initialized,
        "task",
        "create",
        "--title",
        "Lightweight fix",
        "--priority",
        "high",
        "--status",
        "active",
        "--light",
        "--feature",
        "FEAT-123",
    )
    assert code == 0
    second = payload["data"]
    assert second["id"] == "TASK-002"
    assert second["path"] == ".loam/tasks/active/TASK-002.md"
    assert second["sections"] == [
        "Requirement",
        "Acceptance Criteria",
        "Verification Plan",
        "Execution Record",
    ]
    assert any("FEAT-123" in warning for warning in payload["data"]["warnings"])

    code, payload = invoke_json(initialized, "task", "list")
    assert code == 0
    assert [item["id"] for item in payload["data"]] == ["TASK-001", "TASK-002"]
    code, payload = invoke_json(
        initialized, "task", "list", "--status", "active", "--priority", "high"
    )
    assert [item["id"] for item in payload["data"]] == ["TASK-002"]
    code, payload = invoke_json(initialized, "task", "list", "--feature", "FEAT-123")
    assert [item["id"] for item in payload["data"]] == ["TASK-002"]

    code, payload = invoke_json(initialized, "task", "show", "task-002")
    assert code == 0
    assert payload["data"]["meta"]["id"] == "TASK-002"
    assert payload["data"]["path"] == ".loam/tasks/active/TASK-002.md"
    assert "Requirement" in payload["data"]["body"]

    code, payload = invoke_json(
        initialized,
        "task",
        "update",
        "TASK-002",
        "--title",
        "Real fix",
        "--priority",
        "critical",
        "--feature",
        "add:FEAT-456",
        "--feature",
        "remove:FEAT-123",
    )
    assert code == 0
    updated = payload["data"]
    assert updated["title"] == "Real fix"
    assert updated["priority"] == "critical"
    assert updated["features"] == ["FEAT-456"]
    assert payload["data"]["previous"]["title"] == "Lightweight fix"


def test_task_create_with_acceptance_criteria(initialized: Path) -> None:
    code, payload = invoke_json(
        initialized,
        "task",
        "create",
        "--title",
        "Validate login",
        "--acceptance-criteria",
        "Invalid tokens are rejected with 401",
        "--acceptance-criteria",
        "- Valid tokens still succeed\n2. Errors are logged",
    )
    assert code == 0
    data = payload["data"]
    assert data["id"] == "TASK-001"
    path = initialized / data["path"]
    text = path.read_text(encoding="utf-8")
    assert "## Acceptance Criteria\n" in text
    assert "- [ ] Invalid tokens are rejected with 401" in text
    assert "- [ ] Valid tokens still succeed" in text
    assert "- [ ] Errors are logged" in text
    assert "Criterion to be defined before implementation." not in text
    assert "<!-- Each criterion must be objectively checkable. -->" not in text
    assert text.index("## Requirement") < text.index("## Acceptance Criteria")
    assert text.index("## Acceptance Criteria") < text.index("## Verification Plan")

    code, payload = invoke_json(initialized, "task", "show", "TASK-001")
    assert code == 0
    assert "- [ ] Invalid tokens are rejected with 401" in payload["data"]["body"]

    code, payload = invoke_json(
        initialized,
        "task",
        "create",
        "--title",
        "Small task",
        "--light",
        "--acceptance-criteria",
        "- [x] Checkbox input is preserved",
    )
    assert code == 0
    light_text = (initialized / payload["data"]["path"]).read_text(encoding="utf-8")
    assert "- [x] Checkbox input is preserved" in light_text
    assert "Criterion to be defined before implementation." not in light_text
    assert "## Acceptance Criteria" in light_text
    assert "## Verification Plan" in light_text


def test_task_create_without_criteria_keeps_placeholder(initialized: Path) -> None:
    code, payload = invoke_json(initialized, "task", "create", "--title", "No criteria")
    assert code == 0
    text = (initialized / payload["data"]["path"]).read_text(encoding="utf-8")
    assert "- [ ] Criterion to be defined before implementation." in text
    assert "<!-- Each criterion must be objectively checkable. -->" in text

    code, payload = invoke_json(
        initialized, "task", "create", "--title", "Blank criteria", "--acceptance-criteria", "  "
    )
    assert code == 0
    blank_text = (initialized / payload["data"]["path"]).read_text(encoding="utf-8")
    assert "- [ ] Criterion to be defined before implementation." in blank_text


def test_task_ids_advance_and_missing_tasks_error(initialized: Path) -> None:
    invoke(initialized, "task", "create", "--title", "One")
    invoke(initialized, "task", "create", "--title", "Two")
    code, payload = invoke_json(initialized, "task", "create", "--title", "Three")
    assert payload["data"]["id"] == "TASK-003"

    code, payload = invoke_json(initialized, "task", "show", "TASK-999")
    assert code == 2
    assert payload["errors"][0]["code"] == "TASK_NOT_FOUND"
    assert "task list" in payload["errors"][0]["hint"]

    code, payload = invoke_json(initialized, "task", "list", "--status", "invalid")
    assert code == 2
    assert payload["errors"][0]["code"] == "TASK_STATUS_INVALID"


def test_task_completion_guard_and_evidence(initialized: Path) -> None:
    code, payload = invoke_json(initialized, "task", "create", "--title", "Guard me")
    task_id = payload["data"]["id"]

    code, payload = invoke_json(initialized, "task", "update", task_id, "--status", "completed")
    assert code == 1
    assert payload["errors"][0]["code"] == "COMPLETION_BLOCKED"
    assert (initialized / ".loam/tasks/backlog" / f"{task_id}.md").is_file()

    code, payload = invoke_json(
        initialized, "task", "update", task_id, "--status", "blocked"
    )
    assert code == 0
    assert payload["data"]["status"] == "blocked"
    assert payload["data"]["path"] == f".loam/tasks/active/{task_id}.md"

    code, payload = invoke_json(
        initialized, "task", "update", task_id, "--status", "completed", "--force"
    )
    assert code == 0
    assert payload["data"]["path"] == f".loam/tasks/completed/{task_id}.md"
    assert not (initialized / ".loam/tasks/active" / f"{task_id}.md").exists()

    code, payload = invoke_json(initialized, "task", "update", task_id)
    assert code == 2
    assert payload["errors"][0]["code"] == "TASK_NO_CHANGES"

    code, payload = invoke_json(
        initialized, "task", "update", task_id, "--feature", "bogus"
    )
    assert code == 2
    assert payload["errors"][0]["code"] == "TASK_FEATURE_OP_INVALID"


def test_task_without_foundation_errors(project: Path) -> None:
    code, payload = invoke_json(project, "task", "list")
    assert code == 2
    assert payload["errors"][0]["code"] == "NOT_INITIALIZED"
