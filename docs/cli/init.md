---
title: Init
description: Initialize a repository with the LOAM engineering foundation.
---

# loam init

Create the `.loam/` foundation, connect the enabled agent entry points, and seed starter skills.

Run `init` once per project. Re-running it is safe: it restores missing foundation files, refreshes managed blocks, and reports conflicts instead of overwriting content it does not own.

## Usage

```bash
loam init [--dry-run] [--merge-agents] [--agents LIST] [--json]
```

## Options

| Option | What it does | Example |
| --- | --- | --- |
| `--dry-run` | Builds the full plan and prints what would change without writing files or prompting. | `loam init --dry-run` |
| `--merge-agents` | Merges LOAM guidance into an existing `AGENTS.md` instead of reporting a conflict. Existing user content is preserved. | `loam init --merge-agents` |
| `--agents LIST` | Comma-separated agents to enable: `claude`, `codex`, `copilot`, `opencode`, or `all`. Fresh and resume runs default to all four; during reconcile, omitting the flag preserves current agents and passing it adds to them. | `loam init --agents claude,codex` |
| `--json` | Prints one machine-readable JSON envelope instead of the terminal layout. | `loam init --json` |
| `--help` | Shows the short option summary. | `loam init --help` |

Global options such as `--cwd PATH` go before the command:

```bash
loam --cwd ./my-project init
```

## How it works step by step

1. **Scan the project.** LOAM reads the directory name, VCS state, existing agent files, manifests, scripts, source/test/doc paths, and ecosystem signals.
2. **Classify the run mode.**
   - `fresh` — no `.loam/` foundation exists yet.
   - `resume` — `.loam/` exists but the foundation config is missing.
   - `reconcile` — the foundation config exists; existing foundation files are kept unless LOAM owns them and can update them safely.
3. **Plan every target.** The plan lists files to create, update, keep unchanged, preserve, or report as conflicts. It also plans directories, starter skills, and agent entry files.
4. **Ask about `AGENTS.md` when needed.** If a differing root-level `AGENTS.md` exists and neither `--merge-agents` nor `--dry-run` is set, an interactive terminal offers merge, keep, or cancel. Without a terminal (or with `LOAM_NO_PROMPT=1`), the conflict is reported and not modified.
5. **Apply the plan.**
   - Creates `.loam/config/foundation.yaml` and `.loam/config/project.yaml`.
   - Seeds starter files for instructions, context, state, tasks, features, workflows, verification, documentation, tools, reports, and skills.
   - Writes `.loam/verification/checks.yaml` with `checks: []` and commented, disabled candidate checks from detected package scripts and tooling configuration (for example Ruff, ESLint, Prettier, TypeScript, mypy, pyright, Go, Rust, or Flutter). Nothing is enabled automatically.
   - Creates or verifies `AGENTS.md` and upserts managed LOAM blocks in `CLAUDE.md` and `.github/copilot-instructions.md` for enabled agents.
   - Seeds starter skills under `.agents/skills/` and `.claude/skills/` as enabled; existing skill directories are not overwritten.
   - Leaves existing root files that merely share names with foundation files alone; the `.loam/` copy is still created.
6. **Write a report.** Unless `--dry-run` is set, writes `.loam/reports/initialization/init-<timestamp>.md` with the mode, result, created/updated/preserved counts, conflicts, and next steps.
7. **Print the result.** The output lists created modules, discovery status, report path, and the suggested next command (`loam status`).

`init` never invokes an agent. After it finishes, agents read `AGENTS.md` and follow its links into `.loam/`.

## Example: fresh initialization

```bash
loam init
```

```text
◆  loam init · my-project
│
●  Scanning project
│  unknown · no VCS · no agent files
│
●  Creating foundation
│  + config (1 new)             + instructions (6 new)
│  + context (6 new)            + state (4 new)
│  + tasks (2 new)              + features (2 new)
│  + workflows (9 new)          + verification (2 new)
│  + documentation (3 new)      + tools (1 new)
│  + reports (dir)              + skills (22 new)
│  + agent entry (3 new)
│
●  Discovery
│  Project overview     pending
│  Conventions          pending
│  Architecture         pending
│
◆  Foundation ready in 1.5s
    Report  .loam/reports/initialization/init-20261230-060844Z.md
    Next    loam status
```

## Example: preview without writing

```bash
loam init --dry-run --agents claude,codex
```

```text
◆  loam init · my-project
│
●  Scanning project
│  unknown · no VCS · no agent files
│
●  Would create
│  Mode        fresh
│  Agents      claude, codex
│  Skill roots .agents/skills · .claude/skills
│  Changes     38 new · 0 update · 0 preserved · 0 unchanged · 0 conflicts
│  Layout      27 directories
│  Skills      22 to seed · 0 existing
│  Entry files AGENTS.md · CLAUDE.md (managed block)
│
│  ○ config (1 new)             ○ instructions (6 new)
│  ○ context (6 new)            ○ state (4 new)
│  ○ tasks (2 new)              ○ features (2 new)
│  ○ workflows (9 new)          ○ verification (2 new)
│  ○ documentation (3 new)      ○ tools (1 new)
│  ○ reports (dir)              ○ skills (22 new)
│  ○ agent entry (2 new)
│
●  Discovery
│  Project overview     pending
│  Conventions          pending
│  Architecture         pending
│
◆  Nothing was written
    Report  not written (dry run)
    Next    loam init
```

## Example: choosing agents

```bash
loam init --agents claude,codex
```

- `claude` enables the Claude entry (`CLAUDE.md`) and `.claude/skills/`.
- `codex` and `opencode` use `.agents/skills/`.
- `copilot` enables `.github/copilot-instructions.md`.
- `--agents all` enables all four agents and both skill roots.
- On a fresh or resume run, omitting `--agents` is the same as `all`.
- During `reconcile`, omitting `--agents` keeps the currently enabled agents, and passing `--agents` adds to them. The flag cannot disable an already enabled agent.

## What happens to existing files

| Situation | Result |
| --- | --- |
| File missing | Created. |
| File matches what LOAM would write | Kept unchanged (`current`). |
| Managed block file (`CLAUDE.md`, copilot instructions) differs | Managed LOAM block is updated; surrounding user content is preserved. |
| Differing file inside `.loam/` during `reconcile`/`resume` | Preserved (`preserved`), not overwritten; exit `0`. |
| Differing root `AGENTS.md` | Conflict (exit `1`) unless `--merge-agents` is used. |
| Existing skill directory | Left untouched; seeds only fill missing skill files. |
| Root file with the same name as a `.loam/` file, e.g. `config/project.yaml` | Ignored; the `.loam/` copy is still created. |

## JSON output

`loam init --json` returns one envelope with `ok`, `exitCode`, `data`, and `errors`. The `data` object includes:

- `mode`, `dryRun`, `enabledAgents`, `skillRoots`
- `foundationPath`, `directories`
- `discovery` (`projectName`, `hasStructure`, `ecosystems`, `confidence`, `pending`)
- `created`, `updated`, `preserved`, `conflicts`
- `seededSkills`, `existingSkills`, `reportPath`

Conflict entries also appear in `errors` with `code: INIT_CONFLICT`, a message, and the conflicting `path`.

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Initialization completed with no unresolved conflicts. |
| `1` | Initialization completed but conflicts were reported and left untouched. |
| `2` | Invalid invocation, configuration error, or another structured LOAM error. |

## After init

1. Run `loam status` to see what exists.
2. Fill in project discovery documents under `.loam/context/`.
3. Review the commented verification candidates in `.loam/verification/checks.yaml`. Use the verification skill to suggest relevant check kinds (lint, formatting, type-checking, tests, and others based on project evidence) and ask the user which checks to add or enable, or add validated check-only commands manually; set `verification.configured: true` after validation.
4. Run `loam check` to validate the foundation.

## Related documentation

- [CLI Overview](./overview)
- [Status](./status)
- [Project Discovery](../guides/project-discovery)
- [Architecture](../concepts/architecture)
