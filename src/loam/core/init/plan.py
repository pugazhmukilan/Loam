from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

from loam.core import layout
from loam.core.adapters import entrypoints, managed_block, registry
from loam.core.clock import Clock
from loam.core.config.load import load_foundation
from loam.core.config.save import dump_yaml_model
from loam.core.config.schema import FoundationConfig
from loam.core.discovery.discover import discover
from loam.core.discovery.types import DiscoveryResult
from loam.core.errors import LoamError
from loam.core.fs.safe_write import read_text_exact
from loam.core.init.renderers import (
    common_variables,
    render_checks_yaml,
    render_conventions,
    render_project_config,
    render_project_overview,
)
from loam.core.paths import foundation_file, loam_dir
from loam.core.template.manifest import (
    AssetSpec,
    list_skill_template_dirs,
    load_manifest,
    read_template,
)
from loam.core.template.render import render_strict

Mode = Literal["fresh", "resume", "reconcile"]

_AGENT_BY_ASSET = {"claude-entry": "claude", "copilot-entry": "copilot"}
@dataclass
class PlannedFile:
    asset_id: str
    path: str
    root_kind: str
    category: str
    module: str
    strategy: str
    edit_policy: str
    action: str
    content: str | None = None
    message: str = ""


@dataclass
class SkillSeed:
    name: str
    path: str
    action: str


@dataclass
class InitPlan:
    root: Path
    mode: Mode
    discovery: DiscoveryResult
    enabled_agents: list[str]
    skill_roots: dict[str, str]
    variables: dict[str, str]
    files: list[PlannedFile] = field(default_factory=list)
    directories: list[str] = field(default_factory=list)
    gitkeep: list[str] = field(default_factory=list)
    skill_seeds: list[SkillSeed] = field(default_factory=list)
    existing_foundation: FoundationConfig | None = None

    @property
    def created(self) -> list[PlannedFile]:
        return [item for item in self.files if item.action == "create"]

    @property
    def updated(self) -> list[PlannedFile]:
        return [item for item in self.files if item.action == "update"]

    @property
    def current(self) -> list[PlannedFile]:
        return [item for item in self.files if item.action == "current"]

    @property
    def preserved(self) -> list[PlannedFile]:
        return [item for item in self.files if item.action == "preserved"]

    @property
    def conflicts(self) -> list[PlannedFile]:
        return [item for item in self.files if item.action == "conflict"]


def _generated_content(
    asset: AssetSpec,
    discovery: DiscoveryResult,
    variables: dict[str, str],
    clock: Clock,
) -> str:
    if asset.id in ("project-overview", "context-overview"):
        return render_project_overview(discovery, clock)
    if asset.id in ("conventions", "context-conventions"):
        return render_conventions(discovery, clock)
    if asset.id == "project-config":
        return dump_yaml_model(render_project_config(discovery, clock))
    if asset.id == "verification-checks":
        return render_checks_yaml(discovery)
    if asset.strategy == "template":
        return render_strict(read_template(asset.source), variables)
    return read_template(asset.source)


def _asset_applicable(asset: AssetSpec, enabled: list[str]) -> bool:
    agent = _AGENT_BY_ASSET.get(asset.id)
    if agent is not None:
        return agent in enabled
    return True


def _foundation_target(root: Path, asset: AssetSpec) -> Path:
    return loam_dir(root) / asset.target


def _project_target(root: Path, asset: AssetSpec) -> Path:
    return root / asset.target


def _plain_file_plan(
    *,
    existing_text: str | None,
    desired: str,
    mode: Mode,
) -> tuple[str, str | None, str]:
    if existing_text is None:
        return "create", desired, ""
    if existing_text == desired:
        return "current", None, ""
    if mode in ("reconcile", "resume"):
        return "preserved", None, "existing content preserved"
    return "conflict", None, "file already exists with different content; not modified"


def _agents_entry_plan(
    *,
    existing_text: str | None,
    desired: str,
    merge_agents: bool,
    mode: Mode,
) -> tuple[str, str | None, str]:
    if existing_text is None:
        return "create", desired, ""
    if existing_text == desired:
        return "current", None, ""
    if existing_text.strip() == "":
        return "update", desired, ""
    has_any_marker = (
        layout.MANAGED_BEGIN in existing_text or layout.MANAGED_END in existing_text
    )
    if has_any_marker:
        try:
            if managed_block.has_block(existing_text):
                merged = managed_block.upsert_block(existing_text, desired)
                if not merged.endswith("\n"):
                    merged += "\n"
                if merged == existing_text:
                    return "current", None, ""
                return "update", merged, ""
        except LoamError:
            pass
        return (
            "conflict",
            None,
            "AGENTS.md contains malformed LOAM managed-block markers; not modified",
        )
    if merge_agents:
        merged = managed_block.upsert_block(existing_text, desired)
        if not merged.endswith("\n"):
            merged += "\n"
        return "update", merged, ""
    if mode in ("reconcile", "resume"):
        return (
            "conflict",
            None,
            "AGENTS.md exists with different content; use --merge-agents to add LOAM entry content",
        )
    return (
        "conflict",
        None,
        "AGENTS.md already exists with different content; use --merge-agents to merge",
    )


def _entrypoint_plan(
    *,
    agent: str,
    existing_text: str | None,
) -> tuple[str, str | None, str]:
    existing = existing_text or ""
    try:
        desired = entrypoints.desired_entrypoint_text(agent, existing)
    except LoamError as exc:
        return "conflict", None, f"managed block error: {exc.message}"
    if existing_text is None:
        return "create", desired, ""
    if existing == desired:
        return "current", None, ""
    return "update", desired, ""


def _mode_for(root: Path) -> tuple[Mode, FoundationConfig | None]:
    if foundation_file(root).is_file():
        return "reconcile", load_foundation(root)
    if loam_dir(root).exists():
        return "resume", None
    return "fresh", None


def _enabled_agents(
    mode: Mode,
    existing: FoundationConfig | None,
    agents_option: str | None,
) -> list[str]:
    if mode == "reconcile" and existing is not None:
        if agents_option is None:
            return list(existing.adapters.enabled)
        parsed = registry.parse_agents_option(agents_option)
        union = set(existing.adapters.enabled) | set(parsed)
        return [agent for agent in registry.ALL_AGENTS if agent in union]
    return registry.parse_agents_option(agents_option)


def _skill_seeds(root: Path, skill_roots: dict[str, str]) -> list[SkillSeed]:
    seeds: list[SkillSeed] = []
    for _root_key, root_rel in skill_roots.items():
        for name in list_skill_template_dirs():
            dest_rel = f"{root_rel}/{name}"
            dest = root / dest_rel
            seeds.append(
                SkillSeed(
                    name=name,
                    path=dest_rel,
                    action="existing" if dest.exists() else "create",
                )
            )
    return seeds


def build_init_plan(
    root: Path,
    *,
    version: str,
    clock: Clock,
    agents_option: str | None = None,
    merge_agents: bool = False,
) -> InitPlan:
    root = root.resolve()
    if not root.is_dir():
        raise LoamError(
            "ROOT_NOT_FOUND",
            f"Project directory does not exist: {root}",
            hint="Pass an existing directory with --cwd or run from the project root.",
        )
    mode, existing = _mode_for(root)
    enabled = _enabled_agents(mode, existing, agents_option)
    discovery = discover(root)
    skill_roots = registry.enabled_skill_roots(enabled)
    variables = common_variables(
        discovery.project_name, version, layout.FOUNDATION_DIR, clock
    )
    manifest = load_manifest()

    plan = InitPlan(
        root=root,
        mode=mode,
        discovery=discovery,
        enabled_agents=enabled,
        skill_roots=skill_roots,
        variables=variables,
        directories=[
            f"{layout.FOUNDATION_DIR}/{directory}" for directory in manifest.directories
        ],
        gitkeep=list(manifest.gitkeep),
        existing_foundation=existing,
    )
    for _key, rel in skill_roots.items():
        if rel not in plan.directories:
            plan.directories.append(rel)
    plan.skill_seeds = _skill_seeds(root, skill_roots)

    for asset in manifest.assets:
        if asset.root == "skills":
            continue
        if not _asset_applicable(asset, enabled):
            continue
        target = (
            _foundation_target(root, asset)
            if asset.root == "foundation"
            else _project_target(root, asset)
        )
        rel = target.relative_to(root).as_posix()
        existing_text = read_text_exact(target) if target.is_file() else None
        desired = _generated_content(asset, discovery, variables, clock)

        if asset.strategy == "managed-block":
            agent = _AGENT_BY_ASSET.get(asset.id)
            if agent is None:
                continue
            action, content, message = _entrypoint_plan(
                agent=agent, existing_text=existing_text
            )
        elif asset.id == "agents-entry":
            action, content, message = _agents_entry_plan(
                existing_text=existing_text,
                desired=desired,
                merge_agents=merge_agents,
                mode=mode,
            )
        else:
            action, content, message = _plain_file_plan(
                existing_text=existing_text, desired=desired, mode=mode
            )

        plan.files.append(
            PlannedFile(
                asset_id=asset.id,
                path=rel,
                root_kind=asset.root,
                category=asset.category,
                module=asset.module,
                strategy=asset.strategy,
                edit_policy=asset.editPolicy,
                action=action,
                content=content,
                message=message,
            )
        )
    return plan
