from __future__ import annotations

import traceback
from typing import Any

import typer

from loam.cli import ui
from loam.cli.context import debug_enabled, get_state, project_root, wants_json
from loam.cli.help import LoamCommand
from loam.cli.help_text import (
    JSON_HELP,
    SYNC_EPILOG,
    SYNC_HELP,
    SYNC_OPTIONS,
    SYNC_SHORT_HELP,
)
from loam.cli.output.json_out import emit_json, error_dict
from loam.core.adapters.sync_run import SyncResult, run_sync
from loam.core.errors import LoamError


def _sync_data(result: SyncResult) -> dict[str, Any]:
    return {
        "check": result.check,
        "changed": result.changed,
        "pending": result.pending,
        "inSync": result.in_sync,
        "skillActions": [
            {
                "kind": action.kind,
                "skill": action.skill,
                "source": action.source,
                "target": action.target,
                "message": action.message,
            }
            for action in result.skill_actions
        ],
        "entryActions": [
            {"agent": entry.agent, "path": entry.path, "action": entry.action}
            for entry in result.entry_actions
        ],
        "conflicts": [
            {"skill": conflict.skill, "message": conflict.message}
            for conflict in result.conflicts
        ],
    }


def register(app: typer.Typer) -> None:
    @app.command(
        "sync",
        cls=LoamCommand,
        help=SYNC_HELP,
        short_help=SYNC_SHORT_HELP,
        epilog=SYNC_EPILOG,
    )
    def sync_command(
        ctx: typer.Context,
        check: bool = typer.Option(False, "--check", help=SYNC_OPTIONS["check"]),
        prefer: str | None = typer.Option(
            None, "--prefer", metavar="SIDE", help=SYNC_OPTIONS["prefer"]
        ),
        json_output: bool = typer.Option(False, "--json", help=JSON_HELP),
    ) -> None:
        use_json = wants_json(ctx, json_output)
        state = get_state(ctx)
        try:
            root = project_root(ctx)
            result = run_sync(root, check=check, prefer=prefer, clock=state.now())
        except LoamError as exc:
            if use_json:
                emit_json("sync", exc.exit_code, errors=[error_dict(exc)])
            else:
                ui.render_error(exc.message, exc.hint, stderr=True)
            raise typer.Exit(code=exc.exit_code) from None
        except Exception as exc:
            if debug_enabled():
                traceback.print_exc()
            if use_json:
                emit_json(
                    "sync",
                    2,
                    errors=[{"code": "INTERNAL_ERROR", "message": f"Unexpected error: {exc}"}],
                )
            else:
                ui.render_error(f"Unexpected error: {exc}", stderr=True)
            raise typer.Exit(code=2) from None
        exit_code = result.exit_code
        if use_json:
            emit_json("sync", exit_code, data=_sync_data(result))
        else:
            ui.render_sync(result, project_name=root.name or str(root))
        raise typer.Exit(code=exit_code)
