from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import typer

from loam.core.clock import Clock
from loam.core.paths import require_project_root


@dataclass
class CliState:
    cwd: Path
    json_output: bool = False
    clock: Clock | None = None

    def now(self) -> Clock:
        if self.clock is None:
            self.clock = Clock()
        return self.clock


def get_state(ctx: typer.Context) -> CliState:
    state = ctx.obj
    if isinstance(state, CliState):
        return state
    return CliState(cwd=Path.cwd().resolve())


def wants_json(ctx: typer.Context, local: bool) -> bool:
    return bool(local or get_state(ctx).json_output)


def project_root(ctx: typer.Context) -> Path:
    return require_project_root(get_state(ctx).cwd)


def debug_enabled() -> bool:
    return os.environ.get("LOAM_DEBUG", "").strip().lower() in {"1", "true", "yes"}
