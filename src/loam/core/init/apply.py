from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path

from loam.core import layout
from loam.core.adapters import registry, skill_sync
from loam.core.clock import Clock
from loam.core.config.save import write_yaml_model
from loam.core.config.schema import (
    AdapterEntrypoint,
    AdaptersConfig,
    AdapterSkills,
    AssetRecord,
    FoundationConfig,
    FoundationInfo,
    LayoutConfig,
    Settings,
    SkillRoots,
    SyncedSkill,
)
from loam.core.discovery.types import DiscoveryResult
from loam.core.fs.safe_write import (
    atomic_write_bytes,
    atomic_write_text,
    exclusive_write_text,
)
from loam.core.init.plan import InitPlan, PlannedFile
from loam.core.paths import foundation_file, foundation_path
from loam.core.reports.writer import write_report
from loam.core.template.manifest import list_skill_template_files
from loam.core.template.render import render_strict


@dataclass
class InitResult:
    root: Path
    mode: str
    enabled_agents: list[str]
    discovery: DiscoveryResult
    created: list[PlannedFile] = field(default_factory=list)
    updated: list[PlannedFile] = field(default_factory=list)
    preserved: list[PlannedFile] = field(default_factory=list)
    current: list[PlannedFile] = field(default_factory=list)
    conflicts: list[PlannedFile] = field(default_factory=list)
    directories: list[str] = field(default_factory=list)
    skill_roots: dict[str, str] = field(default_factory=dict)
    seeded_skills: list[str] = field(default_factory=list)
    existing_skills: list[str] = field(default_factory=list)
    report_path: str = ""
    foundation: FoundationConfig | None = None
    exit_code: int = 0
    dry_run: bool = False


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _initial_synced(root: Path, foundation: FoundationConfig) -> list[SyncedSkill]:
    roots = skill_sync.root_map(root, foundation)
    if len(roots) == 1:
        key, path = next(iter(roots.items()))
        result: list[SyncedSkill] = []
        for name, skill_dir in sorted(skill_sync.list_skill_dirs(path).items()):
            digest = skill_sync.dir_hash(skill_dir)
            result.append(
                SyncedSkill(
                    name=name,
                    agentsSha=digest if key == "agents" else None,
                    claudeSha=digest if key == "claude" else None,
                )
            )
        return result
    if len(roots) != 2:
        return []
    agents_path = roots.get("agents")
    claude_path = roots.get("claude")
    if agents_path is None or claude_path is None:
        return []
    agents_skills = skill_sync.list_skill_dirs(agents_path)
    claude_skills = skill_sync.list_skill_dirs(claude_path)
    result = []
    for name in sorted(set(agents_skills) & set(claude_skills)):
        agents_sha = skill_sync.dir_hash(agents_skills[name])
        claude_sha = skill_sync.dir_hash(claude_skills[name])
        if agents_sha == claude_sha:
            result.append(
                SyncedSkill(name=name, agentsSha=agents_sha, claudeSha=claude_sha)
            )
    return result


def _build_foundation(
    plan: InitPlan,
    root: Path,
    clock: Clock,
    version: str,
) -> FoundationConfig:
    existing = plan.existing_foundation
    initialized_at = (
        existing.foundation.initializedAt
        if existing is not None
        else clock.timestamp()
    )
    settings = existing.settings if existing is not None else Settings()

    assets: list[AssetRecord] = []
    for planned in sorted(plan.files, key=lambda item: item.path):
        if planned.action == "conflict":
            continue
        target = root / planned.path
        if not target.is_file():
            continue
        assets.append(
            AssetRecord(
                path=planned.path,
                assetId=planned.asset_id,
                editPolicy=planned.edit_policy,
                sha256=_sha256_file(target),
            )
        )

    entrypoints = [
        AdapterEntrypoint(agent=agent, path=path)
        for agent, path in registry.entrypoints_for(plan.enabled_agents).items()
    ]
    skill_roots_config = SkillRoots(
        agents=plan.skill_roots.get("agents"),
        claude=plan.skill_roots.get("claude"),
    )
    foundation = FoundationConfig(
        foundation=FoundationInfo(
            version=version,
            initializedAt=initialized_at,
            updatedAt=clock.timestamp(),
            layout=LayoutConfig(
                root=layout.FOUNDATION_DIR, agentsFile=layout.AGENTS_FILE
            ),
        ),
        adapters=AdaptersConfig(
            enabled=list(plan.enabled_agents),
            entrypoints=entrypoints,
            skills=AdapterSkills(roots=skill_roots_config, synced=[]),
        ),
        modules=list(layout.MODULES),
        settings=settings,
        assets=assets,
    )
    computed = _initial_synced(root, foundation)
    if existing is None:
        foundation.adapters.skills.synced = computed
    else:
        merged = {entry.name: entry for entry in existing.adapters.skills.synced}
        for entry in computed:
            merged[entry.name] = entry
        if len(skill_sync.root_map(root, foundation)) == 2:
            roots = skill_sync.root_map(root, foundation)
            present: set[str] = set()
            for path in roots.values():
                present.update(skill_sync.list_skill_dirs(path))
            merged = {name: entry for name, entry in merged.items() if name in present}
        foundation.adapters.skills.synced = [merged[name] for name in sorted(merged)]
    return foundation


def _render_report_body(result: InitResult) -> str:
    lines = [
        "# LOAM Initialization Report",
        "",
        "## Summary",
        "",
        f"- Mode: `{result.mode}`",
        f"- Result: `{'passed' if not result.conflicts else 'failed'}`",
        f"- Enabled adapters: {', '.join(f'`{a}`' for a in result.enabled_agents) or 'none'}",
        f"- Files created: {len(result.created)}",
        f"- Files updated: {len(result.updated)}",
        f"- Files preserved: {len(result.preserved)}",
        f"- Conflicts: {len(result.conflicts)}",
        f"- Skills seeded: {len(result.seeded_skills)}",
        f"- Pre-existing skills left untouched: {len(result.existing_skills)}",
        "",
    ]

    def section(title: str, items: list[PlannedFile]) -> None:
        lines.append(f"## {title}")
        lines.append("")
        if not items:
            lines.append("- None")
        else:
            for item in items:
                suffix = f" — {item.message}" if item.message else ""
                lines.append(f"- `{item.path}`{suffix}")
        lines.append("")

    section("Created", result.created)
    section("Updated", result.updated)
    section("Preserved", result.preserved)
    section("Conflicts", result.conflicts)
    if result.conflicts:
        lines.extend(
            [
                "Resolve conflicts manually (or rerun with `--merge-agents` for AGENTS.md), then run `loam init` again.",
                "",
            ]
        )
    lines.extend(["## Discovery", ""])
    discovery = result.discovery
    lines.append(f"- Project name: `{discovery.project_name}`")
    if discovery.ecosystems:
        lines.append(
            "- Detected ecosystems: "
            + ", ".join(f"`{item.id}`" for item in discovery.ecosystems)
        )
    else:
        lines.append("- Detected ecosystems: none")
    lines.append(
        f"- Discovery status: `{'partial' if discovery.has_structure else 'pending'}`"
    )
    lines.extend(["", "## Existing Agent Files", ""])
    if discovery.existing_agent_files:
        for item in discovery.existing_agent_files:
            lines.append(f"- `{item}`")
    else:
        lines.append("- None detected")
    lines.extend(
        [
            "",
            "## Next Steps",
            "",
            "- Review the generated foundation and project overview.",
            "- Validate project conventions and pending context documents.",
            "- Configure verification checks in `.loam/verification/checks.yaml`.",
            "- Run `loam check` and `loam status`.",
            "",
        ]
    )
    return "\n".join(lines)


def plan_directory_paths(plan: InitPlan) -> list[str]:
    paths: list[str] = []
    seen: set[str] = set()

    def add(item: str) -> None:
        if item and item not in (".", "") and item not in seen:
            seen.add(item)
            paths.append(item)

    for directory in plan.directories:
        add(directory)
    for planned in plan.files:
        parent = Path(planned.path).parent.as_posix()
        add(parent)
        parts = parent.split("/")
        for index in range(1, len(parts)):
            add("/".join(parts[:index]))
    for directory in list(paths):
        parts = directory.split("/")
        for index in range(1, len(parts)):
            add("/".join(parts[:index]))
    return paths


def _skill_seed_files(
    seed_name: str,
    root_key: str,
    skill_roots: dict[str, str],
    root: Path,
    variables: dict[str, str],
) -> dict[str, bytes]:
    for other_key, other_rel in sorted(skill_roots.items()):
        if other_key == root_key:
            continue
        source = root / other_rel / seed_name
        if source.is_dir():
            return {
                path.relative_to(source).as_posix(): path.read_bytes()
                for path in source.rglob("*")
                if path.is_file()
            }
    rendered: dict[str, bytes] = {}
    for rel, data in sorted(list_skill_template_files(seed_name).items()):
        text = data.decode("utf-8")
        rendered[rel] = render_strict(text, variables).encode("utf-8")
    return rendered


def apply_init_plan(
    plan: InitPlan,
    clock: Clock,
    version: str,
    *,
    dry_run: bool = False,
) -> InitResult:
    root = plan.root
    result = InitResult(
        root=root,
        mode=plan.mode,
        enabled_agents=list(plan.enabled_agents),
        discovery=plan.discovery,
        skill_roots=dict(plan.skill_roots),
        dry_run=dry_run,
    )
    result.directories = plan_directory_paths(plan)
    if dry_run:
        result.created = list(plan.created)
        result.updated = list(plan.updated)
        result.preserved = list(plan.preserved)
        result.current = list(plan.current)
        result.conflicts = list(plan.conflicts)
        plan_seeds = [seed for seed in plan.skill_seeds if seed.action == "create"]
        result.seeded_skills = [seed.path for seed in plan_seeds]
        result.existing_skills = [
            seed.path for seed in plan.skill_seeds if seed.action != "create"
        ]
        result.exit_code = 0
        return result

    for directory in plan_directory_paths(plan):
        (root / directory).mkdir(parents=True, exist_ok=True)

    project_config_plan: PlannedFile | None = None
    for planned in plan.files:
        target = root / planned.path
        if planned.asset_id == "project-config":
            if planned.action in ("create", "update"):
                project_config_plan = planned
            elif planned.action == "preserved":
                result.preserved.append(planned)
            elif planned.action == "conflict":
                result.conflicts.append(planned)
            elif planned.action == "current":
                result.current.append(planned)
            continue
        if planned.action == "conflict":
            result.conflicts.append(planned)
            continue
        if planned.action == "preserved":
            result.preserved.append(planned)
            continue
        if planned.action == "current":
            result.current.append(planned)
            continue
        if planned.action == "create":
            target.parent.mkdir(parents=True, exist_ok=True)
            content = planned.content or ""
            if exclusive_write_text(target, content):
                result.created.append(planned)
            else:
                result.preserved.append(
                    PlannedFile(
                        asset_id=planned.asset_id,
                        path=planned.path,
                        root_kind=planned.root_kind,
                        category=planned.category,
                        module=planned.module,
                        strategy=planned.strategy,
                        edit_policy=planned.edit_policy,
                        action="preserved",
                        message="appeared during initialization; not modified",
                    )
                )
        elif planned.action == "update":
            atomic_write_text(target, planned.content or "")
            result.updated.append(planned)

    for gitkeep in plan.gitkeep:
        target = foundation_path(root, gitkeep)
        if not target.exists():
            exclusive_write_text(target, "")

    for seed in plan.skill_seeds:
        dest = root / seed.path
        if seed.action != "create":
            result.existing_skills.append(seed.path)
            continue
        if dest.exists():
            result.existing_skills.append(seed.path)
            continue
        root_key = next(
            (key for key, rel in plan.skill_roots.items() if seed.path.startswith(rel + "/")),
            "",
        )
        files = _skill_seed_files(
            seed.name, root_key, plan.skill_roots, root, plan.variables
        )
        for rel, data in sorted(files.items()):
            atomic_write_bytes(dest / rel, data)
        result.seeded_skills.append(seed.path)

    if project_config_plan is not None:
        target = root / project_config_plan.path
        if project_config_plan.action == "create":
            target.parent.mkdir(parents=True, exist_ok=True)
            if exclusive_write_text(target, project_config_plan.content or ""):
                result.created.append(project_config_plan)
            else:
                result.preserved.append(project_config_plan)
        else:
            atomic_write_text(target, project_config_plan.content or "")
            result.updated.append(project_config_plan)

    foundation = _build_foundation(plan, root, clock, version)
    write_yaml_model(foundation_file(root), foundation)
    result.foundation = foundation
    result.exit_code = 1 if result.conflicts else 0

    report_meta = {
        "report": "init",
        "generatedAt": clock.timestamp(),
        "mode": plan.mode,
        "result": "passed" if not result.conflicts else "failed",
        "scope": {
            "enabledAgents": list(result.enabled_agents),
            "skillRoots": dict(result.skill_roots),
        },
        "counts": {
            "created": len(result.created),
            "updated": len(result.updated),
            "preserved": len(result.preserved),
            "conflicts": len(result.conflicts),
            "seededSkills": len(result.seeded_skills),
        },
    }
    report = write_report(
        foundation_path(root, layout.INIT_REPORTS_DIR),
        "init",
        clock,
        report_meta,
        _render_report_body(result),
    )
    result.report_path = report.relative_to(root).as_posix()
    return result
