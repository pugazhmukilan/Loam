from __future__ import annotations

import io
from pathlib import Path

import pytest
from conftest import invoke, invoke_json
from rich.text import Text
from typer.testing import CliRunner

from loam.cli import app, ui

runner = CliRunner()


def test_bare_loam_shows_banner_and_commands(project: Path) -> None:
    result = invoke(project)
    assert result.exit_code == 0
    out = result.output
    assert "Building the foundation for agent-driven software development." in out
    assert "Commands" in out
    assert "Get started" in out
    assert "loam <command> --help" in out


def test_json_is_only_json(initialized: Path) -> None:
    result = invoke(initialized, "status", "--json")
    assert result.exit_code == 0
    stdout = result.stdout
    assert stdout.lstrip().startswith("{")
    for marker in ("◆", "◇", "│", "LOAM", "\x1b["):
        assert marker not in stdout
    assert "Building the foundation" not in stdout


def test_no_color_keeps_layout_without_ansi(monkeypatch: pytest.MonkeyPatch) -> None:
    stream = io.StringIO()
    monkeypatch.setenv("NO_COLOR", "1")
    console = ui.make_console(file=stream, force_terminal=True, width=80)
    console.print(Text("accent", style="loam.accent"))
    output = stream.getvalue()
    assert output.strip() == "accent"
    assert "\x1b[" not in output

    monkeypatch.delenv("NO_COLOR", raising=False)
    colored = io.StringIO()
    console = ui.make_console(file=colored, force_terminal=True, width=80)
    console.print(Text("accent", style="loam.accent"))
    assert "\x1b[" in colored.getvalue()


def test_ascii_fallback_when_encoding_cannot_print_glyphs(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(ui, "_stream_encoding", lambda _stream: "ascii")
    result = runner.invoke(app, ["--help"])
    out = result.output
    assert result.exit_code == 0
    assert "LOAM" in out
    assert "█" not in out
    assert "◆" not in out
    assert "◇" not in out
    assert "│" not in out
    assert "│" not in out
    assert "*  Commands" in out
    assert "|  init" in out


def test_narrow_width_wraps_and_stacks_columns(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("COLUMNS", "60")
    result = invoke(project, "init", "--dry-run")
    assert result.exit_code == 0
    out = result.output
    lines = out.splitlines()
    assert lines
    assert all(len(line) <= 60 for line in lines)
    assert "Nothing was written" in out
    assert not (project / ".loam").exists()
    assert not (project / "AGENTS.md").exists()
    assert not any("config" in line and "instructions" in line for line in lines)


def test_human_init_dry_run_writes_nothing(project: Path) -> None:
    result = invoke(project, "init", "--dry-run")
    assert result.exit_code == 0
    out = result.output
    assert "Would create" in out
    assert "Mode" in out
    assert "Agents" in out
    assert "Skill roots" in out
    assert "Changes" in out
    assert "Entry files" in out
    assert "state" in out
    assert "documentation" in out
    assert "tools" in out
    assert "Nothing was written" in out
    assert "Foundation ready" not in out
    assert not (project / ".loam").exists()
    assert not (project / "AGENTS.md").exists()


def test_piped_init_conflict_never_prompts_and_keeps_file(project: Path) -> None:
    agents = project / "AGENTS.md"
    agents.write_text("# My rules\n\nKeep this.\n", encoding="utf-8")
    result = invoke(project, "init")
    assert result.exit_code == 1
    out = result.output
    assert "What should loam do?" not in out
    assert "Conflicts" in out
    assert "AGENTS.md" in out
    assert "Initialized with conflicts" in out
    assert agents.read_text(encoding="utf-8").startswith("# My rules")
    assert (project / ".loam").is_dir()


def test_init_prompt_cancel_writes_nothing(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    agents = project / "AGENTS.md"
    agents.write_text("# My rules\n", encoding="utf-8")
    monkeypatch.setattr(ui, "can_prompt", lambda: True)
    monkeypatch.setattr(ui, "prompt_agents_action", lambda _rail: "cancel")
    result = invoke(project, "init")
    assert result.exit_code == 0
    assert "Cancelled" in result.output
    assert "No files were written." in result.output
    assert not (project / ".loam").exists()
    assert agents.read_text(encoding="utf-8") == "# My rules\n"


def test_init_prompt_merge_merges_existing_agents(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    agents = project / "AGENTS.md"
    agents.write_text("# My rules\n\nKeep this.\n", encoding="utf-8")
    monkeypatch.setattr(ui, "can_prompt", lambda: True)
    monkeypatch.setattr(ui, "prompt_agents_action", lambda _rail: "merge")
    result = invoke(project, "init")
    assert result.exit_code == 0
    assert "Foundation ready in" in result.output
    merged = agents.read_text(encoding="utf-8")
    assert "Keep this." in merged
    assert "<!-- loam:begin -->" in merged


def test_init_does_not_prompt_without_existing_agents(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    called = False

    def fail_prompt(_rail: object) -> str:
        nonlocal called
        called = True
        return "cancel"

    monkeypatch.setattr(ui, "can_prompt", lambda: True)
    monkeypatch.setattr(ui, "prompt_agents_action", fail_prompt)
    result = invoke(project, "init")
    assert result.exit_code == 0
    assert not called


def test_status_uninitialized_shows_next_init(project: Path) -> None:
    result = invoke(project, "status")
    assert result.exit_code == 2
    out = result.output
    assert "loam status" in out
    assert "not initialized" in out
    assert "Next  loam init" in out


def test_task_show_strips_markdown_and_comments(initialized: Path) -> None:
    code, payload = invoke_json(initialized, "task", "create", "--title", "Readable output")
    assert code == 0
    task_id = payload["data"]["id"]
    task_path = initialized / payload["data"]["path"]
    task_path.write_text(
        task_path.read_text(encoding="utf-8")
        + "\n## Extra\n\n**bold** and `code` and [link](https://example.test)\n"
        + "- [ ] checkbox item\n<!-- hidden comment -->\n",
        encoding="utf-8",
    )
    result = invoke(initialized, "task", "show", task_id)
    assert result.exit_code == 0
    out = result.output
    assert "bold" in out
    assert "code" in out
    assert "checkbox item" in out
    assert "link" in out
    for marker in ("## ", "**", "`", "[ ]", "<!--", "hidden comment", "[link]("):
        assert marker not in out
