from __future__ import annotations

import traceback

import typer

from loam.cli import ui
from loam.cli.context import debug_enabled, get_state, project_root, wants_json
from loam.cli.help import LoamCommand
from loam.cli.help_text import CHECK_EPILOG, CHECK_HELP, CHECK_SHORT_HELP, JSON_HELP
from loam.cli.output.json_out import emit_json, error_dict
from loam.core.check.runner import run_checks
from loam.core.errors import LoamError


def register(app: typer.Typer) -> None:
    @app.command(
        "check",
        cls=LoamCommand,
        help=CHECK_HELP,
        short_help=CHECK_SHORT_HELP,
        epilog=CHECK_EPILOG,
    )
    def check_command(
        ctx: typer.Context,
        json_output: bool = typer.Option(False, "--json", help=JSON_HELP),
    ) -> None:
        use_json = wants_json(ctx, json_output)
        state = get_state(ctx)
        try:
            root = project_root(ctx)
            report = run_checks(root, state.now())
        except LoamError as exc:
            if use_json:
                emit_json("check", exc.exit_code, errors=[error_dict(exc)])
            else:
                ui.render_error(exc.message, exc.hint, stderr=True)
            raise typer.Exit(code=exc.exit_code) from None
        except Exception as exc:
            if debug_enabled():
                traceback.print_exc()
            if use_json:
                emit_json(
                    "check",
                    2,
                    errors=[{"code": "INTERNAL_ERROR", "message": f"Unexpected error: {exc}"}],
                )
            else:
                ui.render_error(f"Unexpected error: {exc}", stderr=True)
            raise typer.Exit(code=2) from None
        exit_code = report.exit_code
        if use_json:
            emit_json("check", exit_code, data=report.to_dict())
        else:
            ui.render_check(report, project_name=root.name or str(root))
        raise typer.Exit(code=exit_code)
