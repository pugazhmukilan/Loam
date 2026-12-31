from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml
from conftest import invoke, invoke_json

from loam.core.discovery.discover import discover
from loam.core.init.check_candidates import CheckCandidate, collect_check_candidates


def candidate_yaml(text: str) -> list[dict[str, Any]]:
    lines = text.splitlines()
    start = next(
        index
        for index, line in enumerate(lines)
        if line.startswith("# Detected command candidates")
    )
    yaml_lines: list[str] = []
    for line in lines[start + 1 :]:
        if line == "#":
            continue
        if not line.startswith("# "):
            continue
        content = line[2:]
        if content.startswith("Candidate from "):
            continue
        yaml_lines.append(content)
    return yaml.safe_load("\n".join(yaml_lines))


def test_empty_init_has_no_check_candidates_and_seeds_quality_reference(
    initialized: Path,
) -> None:
    checks_path = initialized / ".loam/verification/checks.yaml"
    text = checks_path.read_text(encoding="utf-8")
    assert yaml.safe_load(text)["checks"] == []
    assert "# Detected command candidates" not in text

    for root in (".agents/skills", ".claude/skills"):
        reference = initialized / root / "verification/references/quality-checks.md"
        assert reference.is_file()
        text = reference.read_text(encoding="utf-8")
        assert "Decision Flow" in text
        for level in (
            "static-analysis",
            "formatting",
            "linting",
            "type-checking",
            "unit-testing",
            "integration-testing",
            "runtime-testing",
            "e2e-testing",
            "regression-testing",
            "architecture-validation",
        ):
            assert f"`{level}`" in text


def test_init_renders_config_tool_candidates_as_disabled_yaml(project: Path) -> None:
    (project / "ruff.toml").write_text("", encoding="utf-8")
    (project / "mypy.ini").write_text("", encoding="utf-8")

    code, _payload = invoke_json(project, "init")
    assert code == 0
    checks_path = project / ".loam/verification/checks.yaml"
    text = checks_path.read_text(encoding="utf-8")
    assert yaml.safe_load(text)["checks"] == []
    assert text.count("#   enabled: false") == 3

    assert candidate_yaml(text) == [
        {
            "id": "lint-python",
            "name": "Ruff lint",
            "level": "linting",
            "command": "ruff check .",
            "enabled": False,
            "appliesTo": ["**/*.py"],
        },
        {
            "id": "format-python",
            "name": "Ruff format check",
            "level": "formatting",
            "command": "ruff format --check .",
            "enabled": False,
            "appliesTo": ["**/*.py"],
        },
        {
            "id": "typecheck-python",
            "name": "mypy type check",
            "level": "type-checking",
            "command": "mypy .",
            "enabled": False,
            "appliesTo": ["**/*.py"],
        },
    ]


def test_collect_check_candidates_maps_all_initial_tool_signals(project: Path) -> None:
    for marker in (
        "ruff.toml",
        "mypy.ini",
        "eslint.config.js",
        ".prettierrc",
        "tsconfig.json",
        ".golangci.yml",
        "clippy.toml",
        "analysis_options.yaml",
        ".rustfmt.toml",
    ):
        (project / marker).write_text("", encoding="utf-8")

    candidates = {item.id: item for item in collect_check_candidates(discover(project))}
    expected = {
        "lint-python": ("linting", "ruff check .", ("**/*.py",)),
        "format-python": ("formatting", "ruff format --check .", ("**/*.py",)),
        "typecheck-python": ("type-checking", "mypy .", ("**/*.py",)),
        "lint-node": (
            "linting",
            "eslint .",
            ("**/*.js", "**/*.jsx", "**/*.ts", "**/*.tsx", "**/*.mjs", "**/*.cjs"),
        ),
        "format-node": (
            "formatting",
            "prettier --check .",
            ("**/*.js", "**/*.jsx", "**/*.ts", "**/*.tsx", "**/*.mjs", "**/*.cjs"),
        ),
        "typecheck-ts": (
            "type-checking",
            "tsc --noEmit",
            ("**/*.js", "**/*.jsx", "**/*.ts", "**/*.tsx", "**/*.mjs", "**/*.cjs"),
        ),
        "lint-go": ("linting", "golangci-lint run", ("**/*.go",)),
        "lint-rust": ("linting", "cargo clippy -- -D warnings", ("**/*.rs",)),
        "lint-dart": ("linting", "flutter analyze", ("**/*.dart",)),
        "format-rust": ("formatting", "cargo fmt -- --check", ("**/*.rs",)),
    }
    assert set(candidates) == set(expected)
    for candidate_id, (level, command, globs) in expected.items():
        candidate: CheckCandidate = candidates[candidate_id]
        assert candidate.level == level
        assert candidate.command == command
        assert candidate.applies_to == globs


def test_node_scripts_suppress_duplicate_config_candidates(project: Path) -> None:
    (project / "package.json").write_text(
        json.dumps(
            {
                "name": "demo",
                "scripts": {
                    "lint": "eslint .",
                    "format:check": "prettier --check .",
                },
            }
        ),
        encoding="utf-8",
    )
    (project / "eslint.config.js").write_text("", encoding="utf-8")
    (project / ".prettierrc").write_text("", encoding="utf-8")
    (project / "tsconfig.json").write_text("", encoding="utf-8")

    code, _payload = invoke_json(project, "init")
    assert code == 0
    text = (project / ".loam/verification/checks.yaml").read_text(encoding="utf-8")
    candidates = candidate_yaml(text)
    ids = [item["id"] for item in candidates]
    assert ids == ["format:check", "lint", "typecheck-ts"]
    assert [item["command"] for item in candidates] == [
        "npm run format:check",
        "npm run lint",
        "tsc --noEmit",
    ]


def test_duplicate_python_linter_ids_are_disambiguated(project: Path) -> None:
    (project / "ruff.toml").write_text("", encoding="utf-8")
    (project / ".flake8").write_text("", encoding="utf-8")

    candidates = collect_check_candidates(discover(project))
    ids = {item.id: item.command for item in candidates}
    assert ids["lint-python"] == "ruff check ."
    assert ids["lint-python-2"] == "flake8 ."


def test_reconcile_preserves_existing_checks_yaml(project: Path) -> None:
    (project / "ruff.toml").write_text("", encoding="utf-8")
    result = invoke(project, "init")
    assert result.exit_code == 0
    checks_path = project / ".loam/verification/checks.yaml"
    custom = "# custom checks\nschemaVersion: 1\ndefaults:\n  timeoutMs: 300000\nchecks: []\n"
    checks_path.write_text(custom, encoding="utf-8")

    code, payload = invoke_json(project, "init")
    assert code == 0
    assert ".loam/verification/checks.yaml" in payload["data"]["preserved"]
    assert checks_path.read_text(encoding="utf-8") == custom
