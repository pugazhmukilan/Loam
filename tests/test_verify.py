from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import yaml
from conftest import invoke, invoke_json

CHECKS_MIXED = {
    "schemaVersion": 1,
    "defaults": {"timeoutMs": 5000},
    "checks": [
        {
            "id": "pass-check",
            "name": "Pass Check",
            "level": "unit-testing",
            "description": "Always passes",
            "command": "echo hello",
            "enabled": True,
        },
        {
            "id": "fail-check",
            "name": "Fail Check",
            "level": "linting",
            "description": "Always fails",
            "command": 'python -c "import sys; sys.exit(3)"',
            "enabled": True,
            "appliesTo": ["src/**"],
        },
        {
            "id": "slow-check",
            "name": "Slow Check",
            "level": "unit-testing",
            "description": "Sleeps past timeout",
            "command": 'python -c "import time; time.sleep(5)"',
            "enabled": True,
            "timeoutMs": 200,
        },
        {
            "id": "off-check",
            "name": "Off Check",
            "level": "linting",
            "description": "Disabled",
            "command": "echo off",
            "enabled": False,
        },
    ],
}


def write_checks(root: Path, data: dict[str, object]) -> None:
    (root / ".loam/verification/checks.yaml").write_text(
        yaml.safe_dump(data, sort_keys=False), encoding="utf-8"
    )


def test_verify_with_no_enabled_checks_is_error(initialized: Path) -> None:
    write_checks(
        initialized,
        {
            "schemaVersion": 1,
            "defaults": {"timeoutMs": 5000},
            "checks": [
                {
                    "id": "off",
                    "name": "Off",
                    "level": "unit-testing",
                    "description": "Disabled",
                    "command": "echo off",
                    "enabled": False,
                }
            ],
        },
    )
    code, payload = invoke_json(initialized, "verify")
    assert code == 2
    assert payload["errors"][0]["code"] == "NO_CHECKS_ENABLED"
    assert not list((initialized / ".loam/verification/reports").glob("verify-*.md"))


def test_verify_all_records_failures_timeout_and_skips(initialized: Path) -> None:
    write_checks(initialized, CHECKS_MIXED)
    code, payload = invoke_json(initialized, "verify")
    assert code == 1
    assert payload["ok"] is False
    data = payload["data"]
    assert data["status"] == "failed"
    assert data["scope"] == "all"
    assert data["counts"] == {"executed": 3, "passed": 1, "failed": 2, "skipped": 1}
    statuses = {item["id"]: item["status"] for item in data["results"]}
    assert statuses == {
        "pass-check": "passed",
        "fail-check": "failed",
        "slow-check": "timeout",
        "off-check": "skipped",
    }
    fail_result = next(item for item in data["results"] if item["id"] == "fail-check")
    assert fail_result["exitCode"] == 3
    slow_result = next(item for item in data["results"] if item["id"] == "slow-check")
    assert "Timed out" in slow_result["error"]
    report = initialized / data["reportPath"]
    assert report.is_file()
    report_text = report.read_text(encoding="utf-8")
    assert "report: verify" in report_text
    assert "result: failed" in report_text
    human = invoke(initialized, "verify")
    assert human.exit_code == 1
    assert "Verification failed" in human.output
    assert "Failure output" in human.output
    assert "Fail Check" in human.output


def test_verify_task_selection_appends_evidence_and_allows_completion(
    initialized: Path,
) -> None:
    write_checks(initialized, CHECKS_MIXED)
    code, payload = invoke_json(initialized, "task", "create", "--title", "Passing work")
    task_id = payload["data"]["id"]
    task_path = initialized / payload["data"]["path"]
    task_path.write_text(
        task_path.read_text(encoding="utf-8").replace("checks: []", "checks: [pass-check]"),
        encoding="utf-8",
    )

    code, payload = invoke_json(initialized, "verify", "--task", task_id)
    assert code == 0
    data = payload["data"]
    assert data["task"] == task_id
    assert data["scope"] == "task"
    assert data["counts"] == {"executed": 1, "passed": 1, "failed": 0, "skipped": 3}
    assert [item["status"] for item in data["results"]] == [
        "passed",
        "skipped",
        "skipped",
        "skipped",
    ]

    text = task_path.read_text(encoding="utf-8")
    assert "Verification passed" in text
    assert data["reportPath"].split("/")[-1] in text
    assert "## Verification Evidence" in text
    human = invoke(initialized, "verify", "--task", task_id)
    assert human.exit_code == 0
    assert f"Task  {task_id}" in human.output
    assert "Verification passed" in human.output

    code, payload = invoke_json(initialized, "task", "update", task_id, "--status", "completed")
    assert code == 0
    assert payload["data"]["status"] == "completed"
    assert payload["data"]["path"] == f".loam/tasks/completed/{task_id}.md"


def test_verify_unknown_task_check_and_mutual_exclusion(initialized: Path) -> None:
    write_checks(initialized, CHECKS_MIXED)
    code, payload = invoke_json(initialized, "task", "create", "--title", "Bad checks")
    task_id = payload["data"]["id"]
    task_path = initialized / payload["data"]["path"]
    task_path.write_text(
        task_path.read_text(encoding="utf-8").replace("checks: []", "checks: [missing-check]"),
        encoding="utf-8",
    )
    code, payload = invoke_json(initialized, "verify", "--task", task_id)
    assert code == 2
    assert payload["errors"][0]["code"] == "CHECK_NOT_FOUND"

    code, payload = invoke_json(
        initialized, "verify", "--task", task_id, "--changed"
    )
    assert code == 2
    assert payload["errors"][0]["code"] == "USAGE_ERROR"


def test_verify_changed_requires_git_and_filters_checks(initialized: Path) -> None:
    write_checks(initialized, CHECKS_MIXED)
    code, payload = invoke_json(initialized, "verify", "--changed")
    assert code == 2
    assert payload["errors"][0]["code"] == "NOT_GIT_REPOSITORY"

    if shutil.which("git") is None:
        return
    for args in (
        ["init", "-q"],
        ["config", "user.email", "test@example.com"],
        ["config", "user.name", "Test"],
    ):
        subprocess.run(["git", *args], cwd=initialized, check=True)
    ignore = initialized / ".gitignore"
    ignore.write_text(
        ".loam/verification/reports/\n.loam/reports/\n__pycache__/\n", encoding="utf-8"
    )
    subprocess.run(["git", "add", "-A"], cwd=initialized, check=True)
    subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=initialized, check=True)

    code, payload = invoke_json(initialized, "verify", "--changed")
    assert code == 1
    results = {item["id"]: item["status"] for item in payload["data"]["results"]}
    assert results["pass-check"] == "passed"
    assert results["slow-check"] == "timeout"
    assert results["fail-check"] == "skipped"
    assert payload["data"]["changedFiles"] == []
    assert payload["data"]["notes"]

    (initialized / "src").mkdir()
    (initialized / "src" / "app.py").write_text("print('x')\n", encoding="utf-8")
    code, payload = invoke_json(initialized, "verify", "--changed")
    assert code == 1
    results = {item["id"]: item["status"] for item in payload["data"]["results"]}
    assert results["fail-check"] == "failed"
    assert "src/app.py" in payload["data"]["changedFiles"]
