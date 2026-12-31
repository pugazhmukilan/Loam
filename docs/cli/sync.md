---
title: Sync
description: Mirror skills between agent roots and refresh LOAM managed entry blocks.
---

# loam sync

Keep the two agent skill roots in sync and refresh LOAM's managed blocks in agent entry files.

Skill roots default to `.agents/skills/` (shared by Codex and OpenCode) and `.claude/skills/` (Claude). Entry files are the enabled agent entry points such as `AGENTS.md`, `CLAUDE.md`, and `.github/copilot-instructions.md`. `sync` never deletes or overwrites a skill when both sides changed differently; it reports a conflict instead.

## Usage

```bash
loam sync [--check] [--prefer SIDE] [--json]
```

## Options and when to use them

| Command | What it does | When to use it |
| --- | --- | --- |
| `loam sync --check` | Plans the sync and prints in-sync skills, pending actions, pending entry-file updates, and conflicts. Writes nothing. Exits `1` when work is pending or conflicts remain. | Before syncing, in reviews, or in CI to verify skills are consistent. |
| `loam sync` | Applies safe skill copies/deletions/record actions, refreshes managed entry blocks, and updates recorded sync hashes. Exits `1` if conflicts remain. | After editing, adding, or removing a skill in one root; when skills are consistent with no conflicts. |
| `loam sync --prefer agents` | Plans conflicting skills from the `.agents/skills/` side. Copies that side over `.claude/skills/`; if the skill is absent on the preferred side, deletes the other copy. | Only after reviewing a conflict and deciding the agents side is correct. |
| `loam sync --prefer claude` | Same as `--prefer agents`, but uses `.claude/skills/` as the source of truth. | Only after reviewing a conflict and deciding the Claude side is correct. |
| `--json` | Prints one machine-readable envelope with actions, paths, conflicts, and exit code. | Scripts, agents, CI. |
| `--help` | Shows the short option summary. | Quick flag lookup. |
| `--cwd PATH` | Global option placed before the command; selects the project directory. | `loam --cwd ./my-project sync --check` |

Notes:

- `--prefer` accepts only `agents` or `claude`. Any other value fails with `PREFER_INVALID`.
- `--prefer` resolves *conflicts*; it does not force-copy skills that are already decided as in-sync or one-sided updates.
- `--check --prefer agents` plans the resolved actions but still writes nothing, and exits `1` while those actions are pending.

## How it works step by step

1. **Load foundation config.** `sync` reads `.loam/config/foundation.yaml`, including enabled adapters, skill roots, recorded synced hashes, and entry-point settings.
2. **Hash every skill directory.** Each skill folder containing a `SKILL.md` gets a SHA-256 hash over its relative file names and contents. Folders starting with `.` or `_` are ignored.
3. **Compare against the recorded baseline.** `foundation.yaml` stores `synced` entries with the last agreed `agentsSha` and `claudeSha` for each skill. Comparing current hashes with that baseline tells LOAM which side changed.
4. **Plan skill actions.** For each skill:
   - Only one side changed since the baseline → copy that side to the other (`agents side changed` / `claude side changed`).
   - Skill exists on one side only and has no baseline → new skill, copy to the other side.
   - Skill deleted on one side and unchanged on the other → propagate the deletion.
   - Both sides changed differently, or both exist with different content and no baseline → conflict (`both skill roots changed differently`).
   - Hashes equal and the baseline matches → in sync.
   - Hashes equal but the baseline is missing or stale → a `record` action queues a baseline update. `--check` reports it as pending and exits `1`; a writing `sync` records the baseline.
5. **Plan entry-file actions.** For each enabled agent, compare its entry file/managed block with what LOAM expects. Missing or stale managed blocks are queued for refresh.
6. **Decide mode.**
   - With `--check`: return the plan without writing. Exit `1` if any skill actions, conflicts, or entry actions are pending; otherwise exit `0`.
   - Without `--check`: apply skill copies/deletions/records, call the entry-point upsert for each enabled agent, and recompute stored skill hashes when both skill roots are enabled.
7. **Update metadata.** If skills, entries, or the stored baseline changed, update `foundation.yaml` (`updatedAt` and synced hashes).
8. **Report.** Print the result and exit `1` if unresolved conflicts remain, otherwise `0`.

Skill mirroring requires both skill roots to be enabled. If only one root is configured, skill planning is a no-op and `sync` focuses on entry blocks.

## Example: everything already in sync

```bash
loam sync --check
```

```text
◆  loam sync · my-project
│
●  Mode
│  check (no files written)
│
●  Skills
│  11 in sync
│
◆  Skills in sync
    Next    loam check
```

```bash
loam sync
```

```text
◆  loam sync · my-project
│
●  Skills
│  11 in sync
│
◆  Already in sync
    Next    loam check
```

## Example: one side changed

You edited `.agents/skills/code-review/SKILL.md`. The baseline says only the agents side changed.

```bash
loam sync --check
```

```text
◆  loam sync · my-project
│
●  Mode
│  check (no files written)
│
●  Skills
│  10 in sync
│
●  Pending actions
│  ○ copy code-review  agents -> claude (agents side changed)
│
◆  Sync changes pending
    Next    loam sync
```

Apply it:

```bash
loam sync
```

```text
◆  loam sync · my-project
│
●  Skills
│  10 in sync
│
●  Actions
│  · copy code-review  agents -> claude (agents side changed)
│
◆  Skills synced
    Next    loam check
```

## Example: both sides changed differently (conflict)

Both `.agents/skills/code-review/SKILL.md` and `.claude/skills/code-review/SKILL.md` were edited after the last sync.

```bash
loam sync --check
```

```text
◆  loam sync · my-project
│
●  Mode
│  check (no files written)
│
●  Skills
│  10 in sync
│
●  Conflicts
│  ✗ code-review
│  both skill roots changed differently
│
◆  Sync conflicts remain
    Next    loam help sync
```

A writing `loam sync` reports the same conflict and does not modify either copy. After reviewing both versions, choose a side:

```bash
loam sync --prefer agents
```

```text
◆  loam sync · my-project
│
●  Skills
│  10 in sync
│
●  Actions
│  · copy code-review  agents -> claude (resolved by --prefer agents)
│
◆  Skills synced
    Next    loam check
```

Using `--prefer claude` would copy `.claude/skills/code-review/` to `.agents/skills/code-review/` instead. If a conflicted skill is missing on the preferred side, choosing that side deletes the copy on the other side.

## What gets written

- Skill files under `.agents/skills/` and `.claude/skills/` (mirroring, new skills, deletions, conflict resolution).
- Managed LOAM blocks in enabled entry files (`AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md`), preserving surrounding user content.
- `foundation.yaml`: `adapters.skills.synced` hashes and `updatedAt` when something changed.

`sync` does not seed arbitrary new skills, edit `checks.yaml`, run tests, or validate the whole foundation. Use `loam check` after syncing.

## JSON output

`loam sync --json` returns an envelope whose `data` contains:

- `root`, `foundationPath`
- `check`, `changed`, `pending`
- `inSync`, `inSyncPaths`
- `skillRoots`
- `skillActions[]` with `kind`, `skill`, `source`, `target`, `message`, `sourcePath`, `targetPath`, and `paths`
- `entryActions[]` with `agent`, `path`, `action`
- `conflicts[]` with the same shape as skill actions

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Synced, already in sync, or `--check` found nothing pending. |
| `1` | Conflicts remain, or `--check` found pending actions or conflicts. |
| `2` | Invalid invocation (for example invalid `--prefer`) or a structured LOAM error. |

## Related documentation

- [Check](./check)
- [Init](./init)
- [Core Concepts](../concepts/core-concepts)
