from __future__ import annotations

from pathlib import Path

from loam.core.clock import Clock
from loam.core.init.apply import InitResult, apply_init_plan
from loam.core.init.plan import build_init_plan


def run_init(
    root: Path,
    *,
    version: str,
    clock: Clock,
    agents: str | None = None,
    merge_agents: bool = False,
    dry_run: bool = False,
) -> InitResult:
    plan = build_init_plan(
        root,
        version=version,
        clock=clock,
        agents_option=agents,
        merge_agents=merge_agents,
    )
    return apply_init_plan(plan, clock, version, dry_run=dry_run)
