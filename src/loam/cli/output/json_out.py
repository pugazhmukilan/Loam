from __future__ import annotations

import json
from typing import Any

import typer

from loam.core.errors import LoamError


def error_dict(error: LoamError) -> dict[str, Any]:
    data: dict[str, Any] = {"code": error.code, "message": error.message}
    if error.hint is not None:
        data["hint"] = error.hint
    if error.path is not None:
        data["path"] = error.path
    return data


def emit_json(
    command: str,
    exit_code: int,
    *,
    data: Any = None,
    errors: list[dict[str, Any]] | None = None,
) -> None:
    envelope = {
        "command": command,
        "ok": exit_code == 0,
        "exitCode": exit_code,
        "data": {} if data is None else data,
        "errors": errors or [],
    }
    typer.echo(json.dumps(envelope, ensure_ascii=False, indent=2))
