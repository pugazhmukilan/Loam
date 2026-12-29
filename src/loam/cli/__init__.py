from __future__ import annotations

from pathlib import Path

import typer

from loam.cli import ui
from loam.cli.commands import (
    check_cmd,
    init_cmd,
    status_cmd,
    sync_cmd,
    task_cmd,
    verify_cmd,
)
from loam.cli.context import CliState
from loam.cli.help import LoamCommand, LoamGroup, long_help_markup
from loam.cli.help_text import (
    CWD_HELP,
    HELP_HELP,
    HELP_OPTIONS,
    HELP_SHORT_HELP,
    JSON_HELP,
    VERSION_HELP,
)


def _version_callback(value: bool) -> None:
    if value:
        ui.render_version()
        raise typer.Exit()


app = typer.Typer(
    name="loam",
    cls=LoamGroup,
    add_completion=False,
    invoke_without_command=True,
    no_args_is_help=False,
    pretty_exceptions_enable=False,
    context_settings={"help_option_names": ["-h", "--help"]},
)


@app.callback()
def callback(
    ctx: typer.Context,
    cwd: Path | None = typer.Option(None, "--cwd", metavar="PATH", help=CWD_HELP),
    json_output: bool = typer.Option(False, "--json", help=JSON_HELP),
    version: bool = typer.Option(
        False,
        "--version",
        callback=_version_callback,
        is_eager=True,
        help=VERSION_HELP,
    ),
) -> None:
    del version
    base = cwd.expanduser() if cwd is not None else Path.cwd()
    ctx.obj = CliState(cwd=base.resolve(), json_output=json_output)
    if ctx.invoked_subcommand is None:
        ui.render_root_screen()
        raise typer.Exit(code=0)


@app.command(
    "help",
    cls=LoamCommand,
    hidden=True,
    help=HELP_HELP,
    short_help=HELP_SHORT_HELP,
)
def help_command(
    topic: list[str] | None = typer.Argument(
        None, metavar="COMMAND", help=HELP_OPTIONS["topic"]
    ),
) -> None:
    parts = tuple(part.strip().lower() for part in (topic or []) if part.strip())
    markup = long_help_markup(parts)
    if markup is None:
        label = " ".join(parts) if parts else "command"
        ui.render_error(
            f"Unknown command: {label}",
            hint="Try loam help init, loam help task, or loam --help.",
        )
        raise typer.Exit(code=2)
    ui.render_long_help(path=" ".join(parts), markup=markup)
    raise typer.Exit(code=0)


init_cmd.register(app)
status_cmd.register(app)
check_cmd.register(app)
app.add_typer(task_cmd.task_app_factory(), name="task")
verify_cmd.register(app)
sync_cmd.register(app)


def main() -> None:
    app()
