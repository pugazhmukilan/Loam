from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from loam.core.adapters import entrypoints, registry, skill_sync
from loam.core.adapters.entrypoints import EntryAction
from loam.core.adapters.skill_sync import SkillAction, SyncPlan
from loam.core.clock import Clock
from loam.core.config.load import load_foundation
from loam.core.config.save import write_yaml_model
from loam.core.config.schema import FoundationConfig, SyncedSkill
from loam.core.errors import LoamError
from loam.core.paths import foundation_file


@dataclass
class SyncResult:
    skill_actions: list[SkillAction] = field(default_factory=list)
    entry_actions: list[EntryAction] = field(default_factory=list)
    conflicts: list[SkillAction] = field(default_factory=list)
    in_sync: list[str] = field(default_factory=list)
    skill_roots: dict[str, str] = field(default_factory=dict)
    check: bool = False
    changed: bool = False
    pending: bool = False
    exit_code: int = 0

    @property
    def ok(self) -> bool:
        return self.exit_code == 0


def _skill_roots_rel(root: Path, foundation: FoundationConfig) -> dict[str, str]:
    mapping = skill_sync.root_map(root, foundation)
    resolved = root.resolve()
    result: dict[str, str] = {}
    for key, path in mapping.items():
        try:
            result[key] = path.resolve().relative_to(resolved).as_posix()
        except ValueError:
            result[key] = path.as_posix()
    return result


def _synced_signature(items: list[SyncedSkill]) -> list[tuple[str, str | None, str | None]]:
    return [(item.name, item.agentsSha, item.claudeSha) for item in items]


def run_sync(
    root: Path,
    *,
    check: bool = False,
    prefer: str | None = None,
    clock: Clock,
) -> SyncResult:
    if prefer not in (None, "agents", "claude"):
        raise LoamError(
            "PREFER_INVALID",
            f"Invalid --prefer value: {prefer}",
            hint="Use --prefer agents or --prefer claude.",
        )
    foundation = load_foundation(root)
    plan: SyncPlan = skill_sync.plan_skill_sync(root, foundation, prefer=prefer)
    enabled = foundation.adapters.enabled

    planned_entries: list[EntryAction] = []
    for agent, target in registry.entrypoints_for(enabled).items():
        state = entrypoints.entrypoint_plan(root, agent)
        if state != "current":
            planned_entries.append(EntryAction(agent, target, state))

    skill_roots = _skill_roots_rel(root, foundation)
    pending = bool(plan.actions or plan.conflicts or planned_entries)
    if check:
        exit_code = 1 if pending else 0
        return SyncResult(
            skill_actions=plan.actions,
            entry_actions=planned_entries,
            conflicts=plan.conflicts,
            in_sync=plan.in_sync,
            skill_roots=skill_roots,
            check=True,
            changed=False,
            pending=pending,
            exit_code=exit_code,
        )

    skills_changed = skill_sync.apply_skill_plan(root, foundation, plan)
    actual_entries: list[EntryAction] = []
    for agent in registry.entrypoints_for(enabled):
        entry_action = entrypoints.ensure_entrypoint(root, agent)
        if entry_action.action != "current":
            actual_entries.append(entry_action)

    old_synced = foundation.adapters.skills.synced
    state_changed = False
    if len(skill_sync.root_map(root, foundation)) == 2:
        new_synced = skill_sync.compute_synced_state(root, foundation, plan)
        if _synced_signature(new_synced) != _synced_signature(old_synced):
            foundation.adapters.skills.synced = new_synced
            state_changed = True
    changed = skills_changed or bool(actual_entries)
    if state_changed or changed:
        foundation.foundation.updatedAt = clock.timestamp()
        write_yaml_model(foundation_file(root), foundation)

    exit_code = 1 if plan.conflicts else 0
    return SyncResult(
        skill_actions=plan.actions,
        entry_actions=actual_entries,
        conflicts=plan.conflicts,
        in_sync=plan.in_sync,
        skill_roots=skill_roots,
        check=False,
        changed=changed or state_changed,
        pending=False,
        exit_code=exit_code,
    )
