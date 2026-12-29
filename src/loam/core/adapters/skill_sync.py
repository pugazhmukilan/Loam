from __future__ import annotations

import contextlib
import hashlib
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from loam.core.config.schema import FoundationConfig, SyncedSkill
from loam.core.fs.safe_write import atomic_write_bytes


@dataclass
class SkillAction:
    kind: str  # copy | delete | record | drop | conflict
    skill: str
    source: str | None = None
    target: str | None = None
    message: str = ""


@dataclass
class SyncPlan:
    actions: list[SkillAction] = field(default_factory=list)
    conflicts: list[SkillAction] = field(default_factory=list)
    in_sync: list[str] = field(default_factory=list)


def dir_hash(skill_dir: Path) -> str:
    digest = hashlib.sha256()
    files = sorted(
        (path for path in skill_dir.rglob("*") if path.is_file()),
        key=lambda path: path.relative_to(skill_dir).as_posix(),
    )
    for path in files:
        rel = path.relative_to(skill_dir).as_posix().encode("utf-8")
        digest.update(rel)
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def list_skill_dirs(root: Path) -> dict[str, Path]:
    if not root.is_dir():
        return {}
    found: dict[str, Path] = {}
    for entry in sorted(root.iterdir()):
        if not entry.is_dir():
            continue
        if entry.name.startswith((".", "_")):
            continue
        if (entry / "SKILL.md").is_file():
            found[entry.name] = entry
    return found


def _all_skill_dirs(root: Path) -> dict[str, Path]:
    if not root.is_dir():
        return {}
    return {
        entry.name: entry
        for entry in sorted(root.iterdir())
        if entry.is_dir() and not entry.name.startswith((".", "_"))
    }


def copy_skill(src_dir: Path, dst_dir: Path) -> None:
    src_files = {
        path.relative_to(src_dir).as_posix(): path
        for path in src_dir.rglob("*")
        if path.is_file()
    }
    if dst_dir.is_dir():
        for existing in sorted(dst_dir.rglob("*"), reverse=True):
            rel = existing.relative_to(dst_dir).as_posix()
            if existing.is_file() and rel not in src_files:
                existing.unlink()
            elif existing.is_dir():
                with contextlib.suppress(OSError):
                    existing.rmdir()
    for rel, path in sorted(src_files.items()):
        atomic_write_bytes(dst_dir / rel, path.read_bytes())


def delete_skill(skill_dir: Path) -> None:
    if skill_dir.is_dir():
        shutil.rmtree(skill_dir)


def root_map(root: Path, foundation: FoundationConfig) -> dict[str, Path]:
    mapping: dict[str, Path] = {}
    roots = foundation.adapters.skills.roots
    if roots.agents:
        mapping["agents"] = root / roots.agents
    if roots.claude:
        mapping["claude"] = root / roots.claude
    return mapping


def base_map(foundation: FoundationConfig) -> dict[str, dict[str, str]]:
    base: dict[str, dict[str, str]] = {}
    for entry in foundation.adapters.skills.synced:
        values: dict[str, str] = {}
        if entry.agentsSha is not None:
            values["agents"] = entry.agentsSha
        if entry.claudeSha is not None:
            values["claude"] = entry.claudeSha
        base[entry.name] = values
    return base


def _conflict_or_prefer(
    plan: SyncPlan,
    name: str,
    prefer: str | None,
    *,
    agents_present: bool,
    claude_present: bool,
    message: str,
) -> None:
    if prefer == "agents":
        if agents_present:
            plan.actions.append(SkillAction("copy", name, "agents", "claude", "resolved by --prefer agents"))
        elif claude_present:
            plan.actions.append(
                SkillAction("delete", name, target="claude", message="resolved by --prefer agents (deleted)")
            )
        return
    if prefer == "claude":
        if claude_present:
            plan.actions.append(SkillAction("copy", name, "claude", "agents", "resolved by --prefer claude"))
        elif agents_present:
            plan.actions.append(
                SkillAction("delete", name, target="agents", message="resolved by --prefer claude (deleted)")
            )
        return
    plan.conflicts.append(SkillAction("conflict", name, message=message))


def plan_skill_sync(
    root: Path,
    foundation: FoundationConfig,
    *,
    prefer: str | None = None,
) -> SyncPlan:
    plan = SyncPlan()
    roots = root_map(root, foundation)
    if len(roots) < 2:
        return plan
    base = base_map(foundation)
    skill_lists = {key: list_skill_dirs(path) for key, path in roots.items()}
    names = sorted({*base.keys(), *(name for names_ in skill_lists.values() for name in names_)})

    def hash_of(key: str, name: str) -> str | None:
        path = skill_lists.get(key, {}).get(name)
        return dir_hash(path) if path is not None else None

    for name in names:
        ha = hash_of("agents", name)
        hc = hash_of("claude", name)
        b = base.get(name)
        ba = b.get("agents") if b else None
        bc = b.get("claude") if b else None

        if ha is None and hc is None:
            if b is not None:
                plan.actions.append(SkillAction("drop", name, message="skill no longer exists in any root"))
            continue

        if ha is not None and hc is None:
            if ba is not None and bc is not None and ba == ha:
                plan.actions.append(
                    SkillAction("delete", name, target="agents", message="deletion propagated (was deleted from claude)")
                )
                plan.actions.append(SkillAction("drop", name, message="drop sync state"))
            elif ba is not None and bc is not None:
                _conflict_or_prefer(
                    plan,
                    name,
                    prefer,
                    agents_present=True,
                    claude_present=False,
                    message="skill deleted on claude side but modified on agents side",
                )
            else:
                plan.actions.append(SkillAction("copy", name, "agents", "claude", "new skill on agents side"))
            continue

        if hc is not None and ha is None:
            if ba is not None and bc is not None and bc == hc:
                plan.actions.append(
                    SkillAction("delete", name, target="claude", message="deletion propagated (was deleted from agents)")
                )
                plan.actions.append(SkillAction("drop", name, message="drop sync state"))
            elif ba is not None and bc is not None:
                _conflict_or_prefer(
                    plan,
                    name,
                    prefer,
                    agents_present=False,
                    claude_present=True,
                    message="skill deleted on agents side but modified on claude side",
                )
            else:
                plan.actions.append(SkillAction("copy", name, "claude", "agents", "new skill on claude side"))
            continue

        # both exist
        assert ha is not None
        assert hc is not None
        if ha == hc:
            if ba != ha or bc != hc:
                plan.actions.append(SkillAction("record", name, message="record sync baseline"))
            else:
                plan.in_sync.append(name)
            continue

        if b is None or ba is None or bc is None:
            _conflict_or_prefer(
                plan,
                name,
                prefer,
                agents_present=True,
                claude_present=True,
                message="skill exists in both roots with different content and no sync baseline",
            )
            continue

        changed_a = ba != ha
        changed_c = bc != hc
        if changed_a and not changed_c:
            plan.actions.append(SkillAction("copy", name, "agents", "claude", "agents side changed"))
        elif changed_c and not changed_a:
            plan.actions.append(SkillAction("copy", name, "claude", "agents", "claude side changed"))
        elif changed_a and changed_c:
            _conflict_or_prefer(
                plan,
                name,
                prefer,
                agents_present=True,
                claude_present=True,
                message="both skill roots changed differently",
            )
        else:
            plan.conflicts.append(
                SkillAction("conflict", name, message="baseline is stale or inconsistent")
            )
    return plan


def apply_skill_plan(root: Path, foundation: FoundationConfig, plan: SyncPlan) -> bool:
    roots = root_map(root, foundation)
    changed = False
    for action in plan.actions:
        if action.kind == "copy" and action.source and action.target:
            src_dir = roots.get(action.source)
            dst_root = roots.get(action.target)
            if src_dir is not None and dst_root is not None:
                src_skill = src_dir / action.skill
                if src_skill.is_dir():
                    copy_skill(src_skill, dst_root / action.skill)
                    changed = True
        elif action.kind == "delete" and action.target:
            dst_root = roots.get(action.target)
            if dst_root is not None:
                delete_skill(dst_root / action.skill)
                changed = True
    return changed


def compute_synced_state(root: Path, foundation: FoundationConfig, plan: SyncPlan) -> list[SyncedSkill]:
    roots = root_map(root, foundation)
    conflicts = {action.skill for action in plan.conflicts}
    old = {entry.name: entry for entry in foundation.adapters.skills.synced}
    result: list[SyncedSkill] = []

    if len(roots) == 2:
        skill_lists = {key: list_skill_dirs(path) for key, path in roots.items()}
        names = sorted({*(name for names_ in skill_lists.values() for name in names_), *old.keys()})
        for name in names:
            if name in conflicts:
                if name in old:
                    result.append(old[name])
                continue
            agents_dir = skill_lists["agents"].get(name)
            claude_dir = skill_lists["claude"].get(name)
            if agents_dir is not None and claude_dir is not None:
                result.append(
                    SyncedSkill(
                        name=name,
                        agentsSha=dir_hash(agents_dir),
                        claudeSha=dir_hash(claude_dir),
                    )
                )
        return result

    for key, path in roots.items():
        for name, skill_dir in sorted(list_skill_dirs(path).items()):
            digest = dir_hash(skill_dir)
            result.append(
                SyncedSkill(
                    name=name,
                    agentsSha=digest if key == "agents" else None,
                    claudeSha=digest if key == "claude" else None,
                )
            )
    return result


def scan_all_skill_dirs(root: Path, foundation: FoundationConfig) -> dict[str, dict[str, Path]]:
    """All non-hidden directories per enabled root (used by checks to catch missing SKILL.md)."""
    return {
        key: _all_skill_dirs(path)
        for key, path in root_map(root, foundation).items()
    }
