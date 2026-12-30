from __future__ import annotations

import time
import traceback
from typing import Any

import typer

from loam import __version__
from loam.cli import ui
from loam.cli.context import debug_enabled, get_state, wants_json
from loam.cli.help import LoamCommand
from loam.cli.help_text import (
    INIT_EPILOG,
    INIT_HELP,
    INIT_OPTIONS,
    INIT_SHORT_HELP,
    JSON_HELP,
)
from loam.cli.output.json_out import emit_json, error_dict
from loam.core import layout
from loam.core.errors import LoamError
from loam.core.init.apply import InitResult, apply_init_plan
from loam.core.init.plan import InitPlan, build_init_plan
from loam.core.init.run import run_init
from loam.core.paths import foundation_rel


def _init_data(result: InitResult) -> dict[str, Any]:
    discovery = result.discovery
    return {
        "mode": result.mode,
        "dryRun": result.dry_run,
        "enabledAgents": result.enabled_agents,
        "skillRoots": result.skill_roots,
        "foundationPath": foundation_rel(layout.FOUNDATION_FILE),
        "directories": list(result.directories),
        "discovery": {
            "projectName": discovery.project_name,
            "hasStructure": discovery.has_structure,
            "ecosystems": [item.id for item in discovery.ecosystems],
            "confidence": discovery.confidence,
            "pending": list(discovery.pending),
        },
        "created": [item.path for item in result.created],
        "updated": [item.path for item in result.updated],
        "preserved": [item.path for item in result.preserved],
        "conflicts": [
            {"path": item.path, "message": item.message} for item in result.conflicts
        ],
        "seededSkills": result.seeded_skills,
        "existingSkills": result.existing_skills,
        "reportPath": result.report_path or None,
        "exitCode": result.exit_code,
    }


def _agents_needs_prompt(plan: InitPlan) -> bool:
    agents_file = plan.root / layout.AGENTS_FILE
    if not agents_file.is_file():
        return False
    for item in plan.files:
        if item.asset_id == "agents-entry":
            return item.action != "current"
    return False


def register(app: typer.Typer) -> None:
    @app.command(
        "init",
        cls=LoamCommand,
        help=INIT_HELP,
        short_help=INIT_SHORT_HELP,
        epilog=INIT_EPILOG,
    )
    def init_command(
        ctx: typer.Context,
        dry_run: bool = typer.Option(
            False, "--dry-run", help=INIT_OPTIONS["dry_run"]
        ),
        merge_agents: bool = typer.Option(
            False, "--merge-agents", help=INIT_OPTIONS["merge_agents"]
        ),
        agents: str | None = typer.Option(
            None, "--agents", metavar="LIST", help=INIT_OPTIONS["agents"]
        ),
        json_output: bool = typer.Option(False, "--json", help=JSON_HELP),
    ) -> None:
        use_json = wants_json(ctx, json_output)
        state = get_state(ctx)

        if use_json:
            try:
                result = run_init(
                    state.cwd,
                    version=__version__,
                    clock=state.now(),
                    agents=agents,
                    merge_agents=merge_agents,
                    dry_run=dry_run,
                )
            except LoamError as exc:
                emit_json("init", exc.exit_code, errors=[error_dict(exc)])
                raise typer.Exit(code=exc.exit_code) from None
            except Exception as exc:
                if debug_enabled():
                    traceback.print_exc()
                emit_json(
                    "init",
                    2,
                    errors=[{"code": "INTERNAL_ERROR", "message": f"Unexpected error: {exc}"}],
                )
                raise typer.Exit(code=2) from None
            exit_code = result.exit_code
            errors = [
                {
                    "code": "INIT_CONFLICT",
                    "message": f"{item.path}: {item.message or 'existing file differs'}",
                    "path": item.path,
                }
                for item in result.conflicts
            ]
            emit_json("init", exit_code, data=_init_data(result), errors=errors)
            raise typer.Exit(code=exit_code)

        rail = ui.Rail()
        try:
            clock = state.now()
            plan = build_init_plan(
                state.cwd,
                version=__version__,
                clock=clock,
                agents_option=agents,
                merge_agents=merge_agents,
            )
            ui.init_start(rail, plan.discovery.project_name, plan.discovery)
            choice = "keep"
            if not dry_run and not merge_agents and _agents_needs_prompt(plan):
                choice = ui.prompt_agents_action(rail) if ui.can_prompt() else "keep"
            if choice == "cancel":
                ui.finish_init_cancelled(rail)
                raise typer.Exit(code=0)
            if choice == "merge" and not merge_agents:
                plan = build_init_plan(
                    plan.root,
                    version=__version__,
                    clock=clock,
                    agents_option=agents,
                    merge_agents=True,
                )
            started_apply = time.perf_counter()
            result = apply_init_plan(plan, clock, __version__, dry_run=dry_run)
            elapsed = f"{time.perf_counter() - started_apply:.1f}s"
            ui.render_init_result(rail, result, elapsed=elapsed)
        except typer.Exit:
            raise
        except LoamError as exc:
            ui.render_error(exc.message, exc.hint, stderr=False)
            raise typer.Exit(code=exc.exit_code) from None
        except Exception as exc:
            if debug_enabled():
                traceback.print_exc()
            ui.render_error(f"Unexpected error: {exc}", stderr=False)
            raise typer.Exit(code=2) from None
        raise typer.Exit(code=result.exit_code)
