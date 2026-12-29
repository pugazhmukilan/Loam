from __future__ import annotations

import traceback

import typer

from loam.cli import ui
from loam.cli.context import debug_enabled, get_state, project_root, wants_json
from loam.cli.help import LoamCommand
from loam.cli.help_text import (
    JSON_HELP,
    VERIFY_EPILOG,
    VERIFY_HELP,
    VERIFY_OPTIONS,
    VERIFY_SHORT_HELP,
)
from loam.cli.output.json_out import emit_json, error_dict
from loam.core.errors import LoamError
from loam.core.verify.runner import run_verification


def register(app: typer.Typer) -> None:
    @app.command(
        "verify",
        cls=LoamCommand,
        help=VERIFY_HELP,
        short_help=VERIFY_SHORT_HELP,
        epilog=VERIFY_EPILOG,
    )
    def verify_command(
        ctx: typer.Context,
        task: str | None = typer.Option(
            None, "--task", metavar="ID", help=VERIFY_OPTIONS["task"]
        ),
        changed: bool = typer.Option(
            False, "--changed", help=VERIFY_OPTIONS["changed"]
        ),
        base: str | None = typer.Option(
            None, "--base", metavar="REF", help=VERIFY_OPTIONS["base"]
        ),
        json_output: bool = typer.Option(False, "--json", help=JSON_HELP),
    ) -> None:
        use_json = wants_json(ctx, json_output)
        state = get_state(ctx)
        try:
            root = project_root(ctx)
            report = run_verification(
                root,
                state.now(),
                task_id=task,
                changed=changed,
                base=base,
            )
        except LoamError as exc:
            if use_json:
                emit_json("verify", exc.exit_code, errors=[error_dict(exc)])
            else:
                ui.render_error(exc.message, exc.hint, stderr=True)
            raise typer.Exit(code=exc.exit_code) from None
        except Exception as exc:
            if debug_enabled():
                traceback.print_exc()
            if use_json:
                emit_json(
                    "verify",
                    2,
                    errors=[{"code": "INTERNAL_ERROR", "message": f"Unexpected error: {exc}"}],
                )
            else:
                ui.render_error(f"Unexpected error: {exc}", stderr=True)
            raise typer.Exit(code=2) from None
        exit_code = report.exit_code
        if use_json:
            emit_json("verify", exit_code, data=report.to_dict())
        else:
            ui.render_verify(report, project_name=root.name or str(root))
        raise typer.Exit(code=exit_code)
