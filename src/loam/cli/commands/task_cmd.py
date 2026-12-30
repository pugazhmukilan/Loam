from __future__ import annotations

import traceback
from typing import Any

import typer

from loam.cli import ui
from loam.cli.context import debug_enabled, get_state, project_root, wants_json
from loam.cli.help import LoamCommand, LoamGroup
from loam.cli.help_text import (
    JSON_HELP,
    TASK_CREATE_EPILOG,
    TASK_CREATE_HELP,
    TASK_CREATE_OPTIONS,
    TASK_CREATE_SHORT_HELP,
    TASK_EPILOG,
    TASK_HELP,
    TASK_LIST_EPILOG,
    TASK_LIST_HELP,
    TASK_LIST_OPTIONS,
    TASK_LIST_SHORT_HELP,
    TASK_SHORT_HELP,
    TASK_SHOW_EPILOG,
    TASK_SHOW_HELP,
    TASK_SHOW_SHORT_HELP,
    TASK_UPDATE_EPILOG,
    TASK_UPDATE_HELP,
    TASK_UPDATE_OPTIONS,
    TASK_UPDATE_SHORT_HELP,
)
from loam.cli.output.json_out import emit_json, error_dict
from loam.core import layout
from loam.core.errors import LoamError
from loam.core.paths import foundation_rel
from loam.core.tasks.store import (
    TaskRecord,
    create_task,
    list_tasks,
    show_task,
    task_detail,
    task_json_item,
    update_task,
)


def _task_next(record: TaskRecord) -> dict[str, str]:
    if record.status in ("active", "blocked"):
        return {
            "command": f"loam verify --task {record.id}",
            "path": foundation_rel(layout.CHECKS_FILE),
        }
    if record.status == "completed":
        return {"command": "loam status", "path": ".loam/state/current-state.md"}
    return {
        "command": f"loam task update {record.id} --status active",
        "path": record.relative_path,
    }


def _fail(command: str, use_json: bool, exc: LoamError) -> None:
    if use_json:
        emit_json(command, exc.exit_code, errors=[error_dict(exc)])
    else:
        ui.render_error(exc.message, exc.hint, stderr=True)
    raise typer.Exit(code=exc.exit_code)


def _unexpected(command: str, use_json: bool, exc: Exception) -> None:
    if debug_enabled():
        traceback.print_exc()
    if use_json:
        emit_json(
            command,
            2,
            errors=[{"code": "INTERNAL_ERROR", "message": f"Unexpected error: {exc}"}],
        )
    else:
        ui.render_error(f"Unexpected error: {exc}", stderr=True)
    raise typer.Exit(code=2)


def task_app_factory() -> typer.Typer:
    task_app = typer.Typer(
        name="task",
        cls=LoamGroup,
        help=TASK_HELP,
        short_help=TASK_SHORT_HELP,
        epilog=TASK_EPILOG,
        no_args_is_help=True,
        add_completion=False,
        pretty_exceptions_enable=False,
    )

    @task_app.command(
        "create",
        cls=LoamCommand,
        help=TASK_CREATE_HELP,
        short_help=TASK_CREATE_SHORT_HELP,
        epilog=TASK_CREATE_EPILOG,
    )
    def create_command(
        ctx: typer.Context,
        title: str | None = typer.Option(
            None, "--title", metavar="TEXT", help=TASK_CREATE_OPTIONS["title"]
        ),
        priority: str = typer.Option(
            "medium", "--priority", metavar="LEVEL", help=TASK_CREATE_OPTIONS["priority"]
        ),
        status: str = typer.Option(
            "backlog", "--status", metavar="STATUS", help=TASK_CREATE_OPTIONS["status"]
        ),
        acceptance_criteria: list[str] | None = typer.Option(
            None,
            "--acceptance-criteria",
            metavar="TEXT",
            help=TASK_CREATE_OPTIONS["acceptance_criteria"],
        ),
        feature: list[str] | None = typer.Option(
            None, "--feature", metavar="FEATURE", help=TASK_CREATE_OPTIONS["feature"]
        ),
        light: bool = typer.Option(False, "--light", help=TASK_CREATE_OPTIONS["light"]),
        json_output: bool = typer.Option(False, "--json", help=JSON_HELP),
    ) -> None:
        use_json = wants_json(ctx, json_output)
        state = get_state(ctx)
        try:
            root = project_root(ctx)
            record, warnings = create_task(
                root,
                clock=state.now(),
                title=title,
                status=status,
                priority=priority,
                features=feature,
                acceptance_criteria=acceptance_criteria,
                light=light,
            )
        except LoamError as exc:
            _fail("task create", use_json, exc)
            return
        except Exception as exc:
            _unexpected("task create", use_json, exc)
            return
        sections = layout.TASK_SECTIONS_LIGHT if light else layout.TASK_SECTIONS_DEFAULT
        if use_json:
            data = task_detail(root, record)
            data.update(
                {
                    "warnings": warnings,
                    "sections": list(sections),
                    "nextStep": f"Review and complete {record.relative_path}",
                    "next": _task_next(record),
                }
            )
            emit_json("task create", 0, data=data)
        else:
            ui.render_task_created(
                record,
                warnings,
                list(sections),
                project_name=root.name or str(root),
            )
        raise typer.Exit(code=0)

    @task_app.command(
        "list",
        cls=LoamCommand,
        help=TASK_LIST_HELP,
        short_help=TASK_LIST_SHORT_HELP,
        epilog=TASK_LIST_EPILOG,
    )
    def list_command(
        ctx: typer.Context,
        status: str | None = typer.Option(
            None, "--status", metavar="LIST", help=TASK_LIST_OPTIONS["status"]
        ),
        priority: str | None = typer.Option(
            None, "--priority", metavar="LEVEL", help=TASK_LIST_OPTIONS["priority"]
        ),
        feature: str | None = typer.Option(
            None, "--feature", metavar="FEATURE", help=TASK_LIST_OPTIONS["feature"]
        ),
        json_output: bool = typer.Option(False, "--json", help=JSON_HELP),
    ) -> None:
        use_json = wants_json(ctx, json_output)
        try:
            root = project_root(ctx)
            statuses = (
                [part.strip() for part in status.split(",") if part.strip()]
                if status
                else None
            )
            records = list_tasks(
                root, statuses=statuses, priority=priority, feature=feature
            )
        except LoamError as exc:
            _fail("task list", use_json, exc)
            return
        except Exception as exc:
            _unexpected("task list", use_json, exc)
            return
        if use_json:
            emit_json("task list", 0, data=[task_json_item(record) for record in records])
        else:
            ui.render_task_list(records, project_name=root.name or str(root))
        raise typer.Exit(code=0)

    @task_app.command(
        "show",
        cls=LoamCommand,
        help=TASK_SHOW_HELP,
        short_help=TASK_SHOW_SHORT_HELP,
        epilog=TASK_SHOW_EPILOG,
    )
    def show_command(
        ctx: typer.Context,
        task_id: str = typer.Argument(
            ..., metavar="ID", help="Task ID, for example TASK-001."
        ),
        json_output: bool = typer.Option(False, "--json", help=JSON_HELP),
    ) -> None:
        use_json = wants_json(ctx, json_output)
        try:
            root = project_root(ctx)
            record = show_task(root, task_id)
        except LoamError as exc:
            _fail("task show", use_json, exc)
            return
        except Exception as exc:
            _unexpected("task show", use_json, exc)
            return
        if use_json:
            data = task_detail(root, record)
            data.update(
                {
                    "meta": record.meta,
                    "body": record.body,
                    "next": _task_next(record),
                }
            )
            emit_json("task show", 0, data=data)
        else:
            ui.render_task_show(record, project_name=root.name or str(root))
        raise typer.Exit(code=0)

    @task_app.command(
        "update",
        cls=LoamCommand,
        help=TASK_UPDATE_HELP,
        short_help=TASK_UPDATE_SHORT_HELP,
        epilog=TASK_UPDATE_EPILOG,
    )
    def update_command(
        ctx: typer.Context,
        task_id: str = typer.Argument(
            ..., metavar="ID", help="Task ID, for example TASK-001."
        ),
        title: str | None = typer.Option(
            None, "--title", metavar="TEXT", help=TASK_UPDATE_OPTIONS["title"]
        ),
        priority: str | None = typer.Option(
            None, "--priority", metavar="LEVEL", help=TASK_UPDATE_OPTIONS["priority"]
        ),
        status: str | None = typer.Option(
            None, "--status", metavar="STATUS", help=TASK_UPDATE_OPTIONS["status"]
        ),
        feature: list[str] | None = typer.Option(
            None, "--feature", metavar="OPERATION", help=TASK_UPDATE_OPTIONS["feature"]
        ),
        force: bool = typer.Option(False, "--force", help=TASK_UPDATE_OPTIONS["force"]),
        json_output: bool = typer.Option(False, "--json", help=JSON_HELP),
    ) -> None:
        use_json = wants_json(ctx, json_output)
        state = get_state(ctx)
        try:
            root = project_root(ctx)
            before, after = update_task(
                root,
                task_id,
                clock=state.now(),
                title=title,
                priority=priority,
                status=status,
                feature_ops=feature,
                force=force,
            )
        except LoamError as exc:
            _fail("task update", use_json, exc)
            return
        except Exception as exc:
            _unexpected("task update", use_json, exc)
            return
        if use_json:
            data: dict[str, Any] = task_detail(root, after)
            data["previous"] = task_detail(root, before)
            data["next"] = _task_next(after)
            emit_json("task update", 0, data=data)
        else:
            ui.render_task_updated(before, after, project_name=root.name or str(root))
        raise typer.Exit(code=0)

    return task_app
