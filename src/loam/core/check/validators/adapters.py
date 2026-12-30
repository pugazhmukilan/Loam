from __future__ import annotations

from loam.core import layout
from loam.core.adapters import managed_block, registry, skill_sync
from loam.core.check.types import CheckContext, Finding
from loam.core.check.validators.common import finding
from loam.core.errors import LoamError
from loam.core.fs.safe_write import read_text_exact

CATEGORY = "agent-integration"
SKILLS_ROOT_DIR = f"{layout.FOUNDATION_DIR}/{layout.SKILL_NAMES and 'skills'}"


def _check_entry(ctx: CheckContext, agent: str) -> list[Finding]:
    findings: list[Finding] = []
    rel_path = registry.ENTRYPOINTS[agent]
    path = ctx.root / rel_path
    if not path.is_file():
        return [
            finding(
                CATEGORY,
                "error",
                "AGENT_ENTRY_MISSING",
                f"Entry file for `{agent}` is missing: {rel_path}",
                path=rel_path,
                hint="Run `loam init` or `loam sync` to restore the managed entry block.",
            )
        ]
    text = read_text_exact(path)
    try:
        body = managed_block.extract_block_body(text)
    except LoamError as exc:
        return [
            finding(
                CATEGORY,
                "error",
                "AGENT_BLOCK_INVALID",
                f"Managed block for `{agent}` is invalid: {exc.message}",
                path=rel_path,
                hint="Keep exactly one <!-- loam:begin --> / <!-- loam:end --> pair.",
            )
        ]
    if body is None:
        findings.append(
            finding(
                CATEGORY,
                "error",
                "AGENT_BLOCK_MISSING",
                f"`{rel_path}` has no LOAM managed block importing @AGENTS.md.",
                path=rel_path,
                hint="Run `loam sync` (or `loam init`) to add the managed block without touching user content.",
            )
        )
        outside = "@AGENTS.md" in text
    else:
        if "@AGENTS.md" not in body:
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "AGENT_BLOCK_BODY",
                    f"Managed block in `{rel_path}` does not reference @AGENTS.md.",
                    path=rel_path,
                    hint="Run `loam sync` to refresh the managed block.",
                )
            )
        locate = managed_block._locate_block(text)
        outside = False
        if locate is not None:
            begin, end = locate
            outside = "@AGENTS.md" in (text[:begin] + text[end:])
        else:
            outside = "@AGENTS.md" in text
    if outside:
        findings.append(
            finding(
                CATEGORY,
                "info",
                "AGENT_IMPORT_OUTSIDE_BLOCK",
                f"`{rel_path}` contains @AGENTS.md outside the LOAM managed block.",
                path=rel_path,
                hint="Keep the import inside the managed block; sync will not modify user text.",
            )
        )
    return findings


def _check_skill_roots(ctx: CheckContext) -> list[Finding]:
    findings: list[Finding] = []
    foundation = ctx.foundation
    if foundation is None:
        return findings
    enabled = foundation.adapters.enabled
    for agent in enabled:
        if agent not in registry.ALL_AGENTS:
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "AGENT_INVALID_ADAPTER",
                    f"Unknown agent adapter id in foundation.yaml: {agent}",
                    path=f"{layout.FOUNDATION_DIR}/{layout.FOUNDATION_FILE}",
                    hint="Use claude, codex, copilot, or opencode.",
                )
            )
    expected_roots = registry.enabled_skill_roots(
        [agent for agent in enabled if agent in registry.ALL_AGENTS]
    )
    actual_roots = foundation.adapters.skills.roots
    actual_map = {"agents": actual_roots.agents, "claude": actual_roots.claude}
    for key, expected in expected_roots.items():
        actual = actual_map.get(key)
        if actual != expected:
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "AGENT_SKILL_ROOT_CONFIG",
                    f"Skill root `{key}` is `{actual}` in foundation.yaml but should be `{expected}`.",
                    path=f"{layout.FOUNDATION_DIR}/{layout.FOUNDATION_FILE}",
                    hint="Skill roots are .agents/skills and .claude/skills; re-run `loam init` to repair config.",
                )
            )
    for key, actual in actual_map.items():
        if actual is not None and key not in expected_roots:
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "AGENT_SKILL_ROOT_CONFIG",
                    f"Skill root `{key}` is configured but its adapter group is not enabled.",
                    path=f"{layout.FOUNDATION_DIR}/{layout.FOUNDATION_FILE}",
                    hint="Remove the stale root or enable the matching agents.",
                )
            )
    for _key, expected in expected_roots.items():
        if not (ctx.root / expected).is_dir():
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "AGENT_SKILL_ROOT_MISSING",
                    f"Expected skill root is missing: {expected}",
                    path=expected,
                    hint="Run `loam init` or `loam sync` to restore the skill root.",
                )
            )
    return findings


def _check_skill_consistency(ctx: CheckContext) -> list[Finding]:
    findings: list[Finding] = []
    foundation = ctx.foundation
    if foundation is None:
        return findings
    roots = skill_sync.root_map(ctx.root, foundation)
    if len(roots) < 2:
        if len(roots) == 1:
            findings.append(
                finding(
                    CATEGORY,
                    "info",
                    "AGENT_SINGLE_SKILL_ROOT",
                    "Only one skill root is enabled; cross-root mirroring checks are skipped.",
                    path=f"{layout.FOUNDATION_DIR}/{layout.FOUNDATION_FILE}",
                )
            )
        return findings
    scan = skill_sync.scan_all_skill_dirs(ctx.root, foundation)
    names = sorted({name for mapping in scan.values() for name in mapping})
    base = skill_sync.base_map(foundation)
    for name in names:
        in_agents = name in scan.get("agents", {})
        in_claude = name in scan.get("claude", {})
        if in_agents != in_claude:
            present_key = "agents" if in_agents else "claude"
            missing_key = "claude" if in_agents else "agents"
            present_rel = f"{foundation.adapters.skills.roots.agents if present_key == 'agents' else foundation.adapters.skills.roots.claude}/{name}"
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "AGENT_SKILL_ONE_ROOT",
                    f"Skill `{name}` exists only in the {present_key} skill root, not in {missing_key}.",
                    path=present_rel,
                    hint="Run `loam sync` to mirror the skill across enabled roots.",
                )
            )
        entry = base.get(name)
        if entry is None:
            for key, mapping in scan.items():
                if name in mapping:
                    root_rel = roots[key].relative_to(ctx.root).as_posix()
                    findings.append(
                        finding(
                            CATEGORY,
                            "error",
                            "AGENT_SKILL_UNSYNCED",
                            f"Skill `{name}` in {root_rel} has no sync-state entry (never synced).",
                            path=f"{root_rel}/{name}",
                            hint="Run `loam sync` to record and reconcile the skill.",
                        )
                    )
            continue
        for key, mapping in scan.items():
            if name not in mapping:
                continue
            baseline = entry.get(key)
            root_rel = roots[key].relative_to(ctx.root).as_posix()
            if baseline is None:
                findings.append(
                    finding(
                        CATEGORY,
                        "error",
                        "AGENT_SKILL_UNSYNCED",
                        f"Skill `{name}` in {root_rel} has no recorded sync baseline for this root.",
                        path=f"{root_rel}/{name}",
                        hint="Run `loam sync` to record the baseline.",
                    )
                )
                continue
            current = skill_sync.dir_hash(mapping[name])
            if current != baseline:
                findings.append(
                    finding(
                        CATEGORY,
                        "error",
                        "AGENT_SKILL_DIVERGED",
                        f"Skill `{name}` in {root_rel} differs from the recorded sync baseline.",
                        path=f"{root_rel}/{name}",
                        hint="Run `loam sync` to reconcile changes.",
                    )
                )
    for name in sorted(base):
        if name not in names:
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "AGENT_SKILL_STATE_ORPHAN",
                    f"Sync state references skill `{name}` that no longer exists in either skill root.",
                    path=f"{layout.FOUNDATION_DIR}/{layout.FOUNDATION_FILE}",
                    hint="Run `loam sync` to drop stale sync state.",
                )
            )
    return findings


def validate(ctx: CheckContext) -> list[Finding]:
    foundation = ctx.foundation
    if foundation is None:
        return []
    findings: list[Finding] = []
    findings.extend(_check_skill_roots(ctx))
    enabled = foundation.adapters.enabled
    for agent in enabled:
        if agent in registry.ENTRYPOINTS:
            findings.extend(_check_entry(ctx, agent))
    findings.extend(_check_skill_consistency(ctx))
    return findings
