from __future__ import annotations

from pathlib import Path

import yaml
from conftest import invoke, invoke_json


def test_fresh_init_check_passes_with_expected_warnings(initialized: Path) -> None:
    code, payload = invoke_json(initialized, "check")
    assert code == 0
    assert payload["ok"] is True
    data = payload["data"]
    assert data["status"] == "passed"
    assert data["summary"]["errors"] == 0
    assert data["summary"]["warnings"] == 7
    assert len(data["categories"]) == 9
    assert all(category["status"] == "passed" for category in data["categories"])
    report_path = initialized / data["reportPath"]
    assert report_path.is_file()
    text = report_path.read_text(encoding="utf-8")
    assert "report: check" in text
    assert "result: passed" in text

    human = invoke(initialized, "check")
    assert human.exit_code == 0
    assert "loam check" in human.output
    assert "Categories" in human.output
    assert "Check passed" in human.output
    assert "7 warnings" in human.output


def test_check_fails_on_task_unknown_feature(initialized: Path) -> None:
    code, payload = invoke_json(
        initialized, "task", "create", "--title", "Broken reference", "--feature", "FEAT-999"
    )
    assert code == 0
    assert payload["data"]["warnings"]

    code, payload = invoke_json(initialized, "check")
    assert code == 1
    assert payload["ok"] is False
    assert payload["data"]["status"] == "failed"
    category = next(
        item for item in payload["data"]["categories"] if item["name"] == "task-documents"
    )
    assert category["status"] == "failed"
    codes = {finding["code"] for finding in category["findings"]}
    assert "TASK_UNKNOWN_FEATURE" in codes


def test_check_reports_structure_and_config_errors(initialized: Path) -> None:
    (initialized / ".loam/instructions/coding-standards.md").unlink()
    foundation_path = initialized / ".loam/config/foundation.yaml"
    foundation = yaml.safe_load(foundation_path.read_text(encoding="utf-8"))
    foundation["foundation"]["version"] = "0.0.0-broken"
    foundation_path.write_text(yaml.safe_dump(foundation, sort_keys=False), encoding="utf-8")

    code, payload = invoke_json(initialized, "check")
    assert code == 1
    categories = {item["name"]: item for item in payload["data"]["categories"]}
    assert categories["structure"]["status"] == "failed"
    codes = {finding["code"] for finding in categories["structure"]["findings"]}
    assert "STRUCTURE_MISSING_FILE" in codes


def test_check_corrupt_config_returns_failed_report(initialized: Path) -> None:
    (initialized / ".loam/config/foundation.yaml").write_text(
        "foundation: [unclosed", encoding="utf-8"
    )
    code, payload = invoke_json(initialized, "check")
    assert code == 1
    assert payload["data"]["status"] == "failed"
    config = next(
        item for item in payload["data"]["categories"] if item["name"] == "configuration"
    )
    assert config["status"] == "failed"
    assert any(finding["code"] == "CONFIG_PARSE_ERROR" for finding in config["findings"])


def test_status_health_transitions_and_attention(initialized: Path) -> None:
    code, payload = invoke_json(initialized, "status")
    assert code == 0
    assert payload["data"]["foundation"]["health"] == "Unchecked"
    assert payload["data"]["integrity"]["lastCheck"] is None

    assert invoke(initialized, "check").exit_code == 0
    code, payload = invoke_json(initialized, "status")
    assert payload["data"]["foundation"]["health"] == "Healthy"
    assert payload["data"]["integrity"]["lastCheck"] == "Passed"
    assert payload["data"]["discovery"]["documents"][0]["status"] == "Pending"

    code, payload = invoke_json(
        initialized, "task", "create", "--title", "Attention task", "--feature", "FEAT-404"
    )
    assert code == 0
    code, payload = invoke_json(initialized, "status")
    assert payload["data"]["foundation"]["health"] == "Needs attention"
    assert any("FEAT-404" in item for item in payload["data"]["attention"])


def test_status_counts_and_feature_summary(initialized: Path) -> None:
    features = initialized / ".loam/features"
    index = features / "feature-index.md"
    index.write_text(
        "# Feature Index\n\n| ID | Name | Status | Map |\n| --- | --- | --- | --- |\n"
        "| FEAT-001 | Auth | needs-update | [Auth](maps/FEAT-001.md) |\n",
        encoding="utf-8",
    )
    (features / "maps" / "FEAT-001.md").write_text(
        "---\nid: FEAT-001\nname: Auth\nstatus: needs-update\nupdated: '2026-12-29'\n---\n\n# Auth\n",
        encoding="utf-8",
    )
    code, payload = invoke_json(
        initialized, "task", "create", "--title", "Auth work", "--feature", "FEAT-001"
    )
    assert code == 0
    assert payload["data"]["warnings"] == []
    code, payload = invoke_json(
        initialized, "task", "create", "--title", "Active work", "--status", "active"
    )
    assert code == 0
    code, payload = invoke_json(initialized, "status")
    data = payload["data"]
    assert data["features"]["maps"] == 1
    assert data["features"]["needsUpdate"] == 1
    assert data["features"]["path"] == ".loam/features"
    assert data["features"]["indexPath"] == ".loam/features/feature-index.md"
    assert data["tasks"]["backlog"] == 1
    assert data["tasks"]["active"] == 1

    human = invoke(initialized, "status")
    assert "loam status" in human.output
    assert "1 backlog" in human.output
    assert "1 active" in human.output
    assert "Next  loam task list" in human.output
