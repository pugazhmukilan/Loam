from __future__ import annotations

import io

import pytest
from rich.console import Console
from rich.text import Text
from typer.testing import CliRunner

from loam.cli import app, ui
from loam.cli.theme import LOAM_PRIMARY, LOAM_THEME

runner = CliRunner()


def test_root_help_explains_loam_and_commands() -> None:
    result = runner.invoke(app, ["--help"])
    out = result.output
    assert result.exit_code == 0
    assert "Building the foundation for agent-driven software development." in out
    assert "Commands" in out
    assert "Get started" in out
    assert "Daily work" in out
    assert "Maintain" in out
    for command in ("init", "status", "task", "verify", "check", "sync"):
        assert f" {command} " in out
    assert "<bool>" not in out
    assert "<path>" not in out
    assert "loam <command> --help" in out
    assert "--json" in out
    assert "--cwd PATH" in out
    positions = [out.index(f" {command} ") for command in ("init", "status", "task", "verify", "check", "sync")]
    assert positions == sorted(positions)


@pytest.mark.parametrize(
    "args",
    [
        ["init", "--help"],
        ["status", "--help"],
        ["check", "--help"],
        ["verify", "--help"],
        ["sync", "--help"],
        ["task", "--help"],
        ["task", "create", "--help"],
        ["task", "list", "--help"],
        ["task", "show", "--help"],
        ["task", "update", "--help"],
    ],
)
def test_commands_have_guided_help(args: list[str]) -> None:
    result = runner.invoke(app, args)
    out = result.output
    assert result.exit_code == 0
    assert out.startswith(" ◆  loam ")
    assert "Options" in out
    assert "Examples" in out
    assert "More detail: loam help" in out
    assert "What it does" not in out
    lowered = out.lower()
    for placeholder in ("<bool>", "<path>", "<text>", "<integer>", "<list>", "<id>"):
        assert placeholder not in lowered


def test_help_shows_clear_option_values_and_defaults_once() -> None:
    result = runner.invoke(app, ["task", "create", "--help"])
    out = result.output
    assert result.exit_code == 0
    assert "--title TEXT" in out
    assert "--priority LEVEL" in out
    assert "--status STATUS" in out
    assert "--acceptance-criteria TEXT" in out
    assert "--feature FEATURE" in out
    assert "(default:" not in out.lower()
    flat = " ".join(out.lower().replace("│", " ").split())
    assert "defaults to medium." in flat
    assert "defaults to backlog." in flat
    assert "defaults to untitled task" in flat


def test_long_help_has_moved_explanations() -> None:
    result = runner.invoke(app, ["help", "init"])
    out = result.output
    assert result.exit_code == 0
    assert "What it does" in out
    assert "When to use it" in out
    assert "How agents use it" in out
    assert "`" not in out
    assert "**" not in out

    task_result = runner.invoke(app, ["help", "task", "create"])
    assert task_result.exit_code == 0
    assert "What it does" in task_result.output


def test_theme_uses_bf40bf() -> None:
    assert LOAM_PRIMARY == "#BF40BF"
    assert ui.ACCENT == "#BF40BF"
    assert ui.ACCENT_LIGHT == "#E29BE2"
    assert "loam.heading" in LOAM_THEME.styles
    stream = io.StringIO()
    console = Console(
        theme=ui.build_theme(light=False),
        file=stream,
        force_terminal=True,
        color_system="truecolor",
    )
    console.print(Text("accent", style="loam.accent"))
    assert "38;2;191;64;191" in stream.getvalue()
