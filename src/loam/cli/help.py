from __future__ import annotations

from typing import Any

from rich.text import Text
from typer.core import TyperArgument, TyperCommand, TyperGroup, TyperOption

from loam.cli import ui
from loam.cli.help_text import (
    CHECK_HELP,
    HELP_OPTION_HELP,
    INIT_HELP,
    ROOT_HELP,
    STATUS_HELP,
    SYNC_HELP,
    TASK_CREATE_HELP,
    TASK_HELP,
    TASK_LIST_HELP,
    TASK_SHOW_HELP,
    TASK_UPDATE_HELP,
    VERIFY_HELP,
)

_PREFERRED_ORDER = {
    name: index
    for index, name in enumerate(
        ("init", "status", "task", "check", "verify", "sync", "help")
    )
}

_SUMMARIES: dict[tuple[str, ...], tuple[str, ...]] = {
    ("init",): (
        "Create the .loam/ foundation and agent entry files.",
        "Existing files are never silently overwritten.",
    ),
    ("status",): ("Show foundation health, progress, and the next command.",),
    ("check",): ("Validate the foundation and report issues without changing files.",),
    ("verify",): ("Run configured verification checks and record evidence.",),
    ("sync",): ("Mirror skills between agent roots and refresh managed entry blocks.",),
    ("task",): ("Create, list, inspect, and update work items.",),
    ("task", "create"): ("Create a new task in the backlog or active folder.",),
    ("task", "list"): (
        "List tasks with optional status, priority, and feature filters.",
    ),
    ("task", "show"): ("Show a task document and its metadata.",),
    ("task", "update"): (
        "Update task fields, features, or move it between statuses.",
    ),
    ("help",): ("Show detailed guidance for a command.",),
}

_SHARED_OPTION_SUMMARIES: dict[str, str] = {
    "cwd": "Project directory to operate in",
    "json_output": "Print machine-readable JSON",
    "help": "Show this help and exit",
}

_OPTION_SUMMARIES: dict[tuple[tuple[str, ...], str], str] = {
    (("init",), "dry_run"): "Preview changes, write nothing",
    (("init",), "merge_agents"): "Merge into an existing AGENTS.md",
    (("init",), "agents"): "Agents to enable: claude, codex, copilot, opencode, all",
    (("verify",), "task"): "Select checks for a task and record evidence",
    (("verify",), "changed"): "Run checks for changed files",
    (("verify",), "base"): "Base ref for --changed",
    (("sync",), "check"): "Inspect pending changes without writing",
    (("sync",), "prefer"): "Resolve conflicts from agents or claude",
    (("task", "create"), "title"): "Task title; defaults to Untitled Task",
    (("task", "create"), "priority"): "low, medium, high, or critical. Defaults to medium.",
    (("task", "create"), "status"): "backlog or active. Defaults to backlog.",
    (("task", "create"), "feature"): "Feature ID to link; repeat to add more",
    (("task", "create"), "light"): "Use the smaller task template",
    (("task", "list"), "status"): "Filter by status (comma-separated)",
    (("task", "list"), "priority"): "Filter by priority",
    (("task", "list"), "feature"): "Filter by feature ID",
    (("task", "update"), "title"): "New task title",
    (("task", "update"), "priority"): "New priority: low, medium, high, or critical",
    (("task", "update"), "status"): "New status: backlog, active, blocked, completed",
    (("task", "update"), "feature"): "Feature operation: add:ID or remove:ID",
    (("task", "update"), "force"): "Complete without verification evidence",
}

_EXAMPLES: dict[tuple[str, ...], list[tuple[str, str | None]]] = {
    ("init",): [
        ("loam init --dry-run", "# see the plan first"),
        ("loam init", "# apply it"),
    ],
    ("status",): [
        ("loam status", None),
        ("loam status --json", None),
    ],
    ("check",): [
        ("loam check", None),
        ("loam check --json", None),
    ],
    ("verify",): [
        ("loam verify", None),
        ("loam verify --task TASK-001", None),
        ("loam verify --changed --base main", None),
    ],
    ("sync",): [
        ("loam sync --check", "# inspect without writing"),
        ("loam sync", "# apply pending changes"),
    ],
    ("task",): [
        ("loam task list", None),
        ("loam task create --title \"Add login validation\"", None),
        ("loam task show TASK-001", None),
    ],
    ("task", "create"): [
        ("loam task create --title \"Add login validation\"", None),
        (
            "loam task create --title \"Fix token refresh\" --priority high --status active",
            None,
        ),
        ("loam task create --title \"Document API\" --feature FEAT-001 --light", None),
    ],
    ("task", "list"): [
        ("loam task list", None),
        ("loam task list --status backlog,active --priority high", None),
        ("loam task list --feature FEAT-001 --json", None),
    ],
    ("task", "show"): [
        ("loam task show TASK-001", None),
        ("loam task show TASK-001 --json", None),
    ],
    ("task", "update"): [
        ("loam task update TASK-001 --status active", None),
        (
            "loam task update TASK-001 --priority high --title \"Clarify login validation\"",
            None,
        ),
        (
            "loam task update TASK-001 --feature add:FEAT-002 --feature remove:FEAT-001",
            None,
        ),
        ("loam task update TASK-001 --status completed", None),
    ],
    ("help",): [
        ("loam help init", None),
        ("loam help task create", None),
    ],
}

_LONG_HELP: dict[tuple[str, ...], str] = {
    (): ROOT_HELP,
    ("init",): INIT_HELP,
    ("status",): STATUS_HELP,
    ("check",): CHECK_HELP,
    ("verify",): VERIFY_HELP,
    ("sync",): SYNC_HELP,
    ("task",): TASK_HELP,
    ("task", "create"): TASK_CREATE_HELP,
    ("task", "list"): TASK_LIST_HELP,
    ("task", "show"): TASK_SHOW_HELP,
    ("task", "update"): TASK_UPDATE_HELP,
}


def _command_parts(ctx: Any) -> tuple[str, ...]:
    p = ctx.command_path.split()
    if "loam" in p:
        p = p[p.index("loam") + 1 :]
    return tuple(part for part in p if not part.startswith("-"))


def _param_help(param: Any) -> str:
    name = getattr(param, "name", "")
    if name == "help":
        return HELP_OPTION_HELP
    return (param.help or "").strip()


def _metavar(param: Any) -> str:
    metavar = getattr(param, "metavar", None)
    if metavar:
        return str(metavar)
    annotation = getattr(getattr(param, "type_descriptor", None), "annotation", None)
    if annotation is str:
        return "TEXT"
    if annotation is int:
        return "INTEGER"
    if annotation is not None and str(annotation).endswith("Path"):
        return "PATH"
    if annotation is not None and "list" in str(annotation).lower():
        return "LIST"
    return "VALUE"


def _option_label(param: TyperOption) -> tuple[str, str | None]:
    names = ", ".join([*param.opts, *param.secondary_opts])
    if param.is_flag:
        return names, None
    return names, _metavar(param)


def _usage_tail(command: Any, ctx: Any, is_group: bool) -> str:
    parts: list[str] = []
    params = list(command.get_params(ctx))
    for param in params:
        if isinstance(param, TyperArgument) and not getattr(param, "hidden", False):
            metavar = param.metavar or getattr(param, "name", "ARG").upper()
            parts.append(str(metavar) if param.required else f"[{metavar}]")
    if is_group:
        parts.append("COMMAND")
    if any(isinstance(param, TyperOption) and not getattr(param, "hidden", False) for param in params):
        parts.append("[options]")
    return " ".join(parts)


def _command_summary(command: Any, parts: tuple[str, ...]) -> str:
    if parts in _SUMMARIES:
        return _SUMMARIES[parts][0]
    short = getattr(command, "short_help", None)
    if short:
        return str(short)
    help_text = (getattr(command, "help", None) or "").splitlines()
    return help_text[0].strip() if help_text else ""


def render_loam_help(command: Any, ctx: Any) -> None:
    is_group = isinstance(command, TyperGroup)
    if not isinstance(command, TyperCommand) and not is_group:
        ui.render_root_screen()
        return
    parts = _command_parts(ctx)
    if not parts:
        ui.render_root_screen()
        return
    summary = list(_SUMMARIES.get(parts, (_command_summary(command, parts),)))
    options: list[tuple[str, str | None, str]] = []
    arguments: list[tuple[str, str | None, str]] = []
    for param in command.get_params(ctx):
        if getattr(param, "hidden", False):
            continue
        if isinstance(param, TyperArgument):
            metavar = param.metavar or getattr(param, "name", "ARG").upper()
            label = str(metavar) if param.required else f"[{metavar}]"
            arguments.append((label, None, _param_help(param)))
        elif isinstance(param, TyperOption):
            label, value = _option_label(param)
            name = getattr(param, "name", "")
            description = (
                _OPTION_SUMMARIES.get((parts, str(name)))
                or _SHARED_OPTION_SUMMARIES.get(str(name))
                or _param_help(param)
            )
            options.append((label, value, description))
    commands: list[tuple[str, str]] = []
    if is_group:
        for name in command.list_commands(ctx):
            sub = command.get_command(ctx, name)
            if sub is None or getattr(sub, "hidden", False):
                continue
            commands.append((name, _command_summary(sub, (*parts, name))))

    rail = ui.Rail()
    usage = _usage_tail(command, ctx, is_group)
    usage_text = Text()
    usage_text.append("loam", style="loam.accent")
    usage_text.append(" " + " ".join(parts), style="loam.accent")
    if usage:
        usage_text.append(" ")
        usage_text.append(rail.text(usage), style="loam.accent.light")
    rail.start_text(usage_text)
    for line in summary[:2]:
        rail.line(line)
    if arguments:
        rail.step("Arguments")
        rail.columns(
            [(label, description) for label, _value, description in arguments]
        )
    rail.step("Options")
    option_rows: list[tuple[Text, str]] = []
    for label, value, description in options:
        text = Text(rail.text(label), style="loam.accent")
        if value:
            text.append(" ")
            text.append(rail.text(value), style="loam.accent.light")
        option_rows.append((text, description))
    rail.columns(option_rows)
    if commands:
        rail.step("Commands")
        rail.columns(commands)
    rail.step("Examples")
    examples = _EXAMPLES.get(parts, [])
    if examples:
        width = max((len(command) for command, _ in examples), default=0)
        for example, comment in examples:
            text = Text(rail.text(example), style="loam.example")
            if comment:
                text.append(" " * max(5, width - len(example) + 5))
                text.append(rail.text(comment), style="loam.muted")
            rail.line(text)
    else:
        rail.line("none", style="loam.muted")
    closing = Text()
    closing.append("More detail: ", style="loam.muted")
    closing.append(f"loam help {' '.join(parts)}", style="loam.accent")
    rail.end(closing)


class LoamCommand(TyperCommand):
    def format_help(self, ctx: Any, formatter: Any) -> None:
        del formatter
        render_loam_help(self, ctx)


class LoamGroup(TyperGroup):
    def list_commands(self, ctx: Any) -> list[str]:
        commands = list(super().list_commands(ctx))
        return sorted(
            commands,
            key=lambda name: (
                _PREFERRED_ORDER.get(name, len(_PREFERRED_ORDER)),
                commands.index(name),
            ),
        )

    def format_help(self, ctx: Any, formatter: Any) -> None:
        del formatter
        render_loam_help(self, ctx)


def long_help_markup(topic: tuple[str, ...]) -> str | None:
    return _LONG_HELP.get(topic)
