from __future__ import annotations

import traceback

import typer

from loam.cli import ui
from loam.cli.context import debug_enabled, get_state, project_root, wants_json
from loam.cli.help import LoamCommand
from loam.cli.help_text import JSON_HELP, STATUS_EPILOG, STATUS_HELP, STATUS_SHORT_HELP
from loam.cli.output.json_out import emit_json, error_dict
from loam.core.errors import LoamError
from loam.core.status.collect import collect_status


def register(app: typer.Typer) -> None:
    @app.command(
        "status",
        cls=LoamCommand,
        help=STATUS_HELP,
        short_help=STATUS_SHORT_HELP,
        epilog=STATUS_EPILOG,
    )
    def status_command(
        ctx: typer.Context,
        json_output: bool = typer.Option(False, "--json", help=JSON_HELP),
    ) -> None:
        use_json = wants_json(ctx, json_output)
        state = get_state(ctx)
        try:
            root = project_root(ctx)
            report = collect_status(root)
        except LoamError as exc:
            if use_json:
                emit_json("status", exc.exit_code, errors=[error_dict(exc)])
            elif exc.code == "NOT_INITIALIZED":
                ui.render_status_uninitialized(state.cwd.name or str(state.cwd))
            else:
                ui.render_error(exc.message, exc.hint, stderr=True)
            raise typer.Exit(code=exc.exit_code) from None
        except Exception as exc:
            if debug_enabled():
                traceback.print_exc()
            if use_json:
                emit_json(
                    "status",
                    2,
                    errors=[{"code": "INTERNAL_ERROR", "message": f"Unexpected error: {exc}"}],
                )
            else:
                ui.render_error(f"Unexpected error: {exc}", stderr=True)
            raise typer.Exit(code=2) from None
        if use_json:
            emit_json("status", 0, data=report.to_dict())
        else:
            ui.render_status(report)
        raise typer.Exit(code=0)
