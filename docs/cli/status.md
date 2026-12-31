---
title: Status
description: Read foundation health, discovery state, task counts, and the suggested next command.
---

# loam status

Show a read-only orientation summary of where the project stands and what to run next.

`status` is a dashboard, not a validator. It does not run checks, run tests, or modify files. It reads existing files and the latest report results. Health comes from the newest validation report written by `loam check`; verification state comes from the newest verification report written by `loam verify`.

## Usage

```bash
loam status [--json]
```

## Options

| Option | What it does | Example |
| --- | --- | --- |
| No option | Prints the human summary: foundation health, discovery, task counts, verification state, and `Next`. | `loam status` |
| `--json` | Prints one machine-readable envelope with the full structured report, including attention items, current state, feature/agent details, and report paths. | `loam status --json` |
| `--cwd PATH` | Global option placed before the command; selects the project directory. | `loam --cwd ./my-project status` |
| `--help` | Shows the short option summary. | `loam status --help` |

## How it works step by step

1. **Resolve the project root.** LOAM searches for `.loam/config/foundation.yaml`. If none is found, it reports `not initialized` and suggests `loam init` (exit `2`; `--json` returns a structured error).
2. **Load configuration.** Read `.loam/config/foundation.yaml` and `.loam/config/project.yaml` for project name, description, foundation version, timestamps, enabled agents, skill roots, and discovery status/confidence.
3. **Read context documents.** For each known document under `.loam/context/` (`project-overview.md`, `architecture.md`, `conventions.md`, `constraints.md`, `glossary.md`), read frontmatter `status`; unknown or missing values show as `pending`.
4. **Scan features.** Count feature maps under `.loam/features/maps/`, count maps with `status: needs-update`, and collect known feature ids from map frontmatter and `feature-index.md`.
5. **Scan tasks.** Walk `.loam/tasks/backlog/`, `active/`, and `completed/` and parse frontmatter. Count statuses and build attention items for:
   - unreadable or missing frontmatter
   - duplicate task ids
   - unknown status values
   - status/folder mismatches (for example `status: backlog` inside `active/`)
   - task feature references that are not in the feature index
6. **Read latest reports.** Find the newest `verify-*.md` under `.loam/verification/reports/`, the newest `check-*.md` under `.loam/reports/validation/`, and the newest init report under `.loam/reports/initialization/`. Read frontmatter `result`.
7. **Read current state.** Parse `.loam/state/current-state.md` for `phase`, `focus`, `blockers`, and `nextAction`; find the newest handoff under `.loam/state/handoffs/` for `lastHandoff`.
8. **Compute health.** Use the newest check report result plus attention items (table below).
9. **Compute `Next`.** Apply the documented rule order (table below).
10. **Render** the human layout or JSON payload. Exit `0` on success.

## What the human view shows

| Section | What it means |
| --- | --- |
| Foundation | Health: `healthy`, `unchecked`, `needs attention`, or `not initialized`. |
| Discovery | Status of each context document (`pending`, `partial`, or `discovered`; `discovered` is the display label for `status: complete`). |
| Tasks | Counts: backlog, active, blocked, completed (`done`). Blocked tasks live in `active/`. |
| Verification | Last verification result: `not run`, `last run passed`, or `last run failed`. |
| Next | One suggested next command. |

The JSON payload exposes more: `root`, `project`, `foundation`, `agents` (enabled, entrypoints, skill roots), `discovery` (documents with paths), `tasks` (counts and paths), `features`, `verification`, `integrity` (last check, report path), `attention`, `current` (phase, focus, blockers, nextAction, lastHandoff, paths), `reports` (latest reports and directories), `next` (`command`, `path`), and `counts`.

## Health rules

| Health | Rule |
| --- | --- |
| `unchecked` | No `check-*.md` report exists under `.loam/reports/validation/` yet. Run `loam check`. |
| `needs attention` | The newest check report result is `failed`, or the attention list is non-empty. |
| `healthy` | The newest check report result is `passed` and there are no attention items. |

`status` reads the result from the last report; it does not rerun validation. If foundation files changed after a check, run `loam check` again before trusting `healthy`.

## Suggested next command

`Next` is the first rule that applies:

| Priority | Condition | Next command | Path context |
| --- | --- | --- | --- |
| 1 | Project is not initialized | `loam init` | Project root |
| 2 | Blocked tasks exist | `loam task list --status blocked` | `.loam/tasks/active` |
| 3 | Last verification result is `failed` | `loam verify` | `.loam/verification/checks.yaml` |
| 4 | Otherwise | `loam task list` | `.loam/tasks` |

## Example output

```bash
loam status
```

```text
◆  loam status · my-project
│
●  Foundation
│  ● healthy
│
●  Discovery
│  Project overview     pending
│  Architecture         pending
│  Conventions          pending
│  Constraints          pending
│  Glossary             pending
│
●  Tasks
│  1 backlog · 0 active · 1 blocked · 0 done
│
●  Verification
│  ○ not run
│
◆  Next  loam task list --status blocked
```

In this example a check has passed (`healthy`), verification has not run, and one task is blocked, so `Next` points to the blocked-task list.

Uninitialized project:

```text
◆  loam status · my-project
│
●  Foundation
│  ● not initialized
│
◆  Next  loam init
```

## Status, check, and verify compared

| Command | What it tells you | Runs checks? | Writes a report? |
| --- | --- | --- | --- |
| `loam status` | Current summary, health, attention items, and next command | No | No |
| `loam check` | Whether the foundation is valid; prints issue codes and paths | Built-in foundation validators | `.loam/reports/validation/check-*.md` |
| `loam verify` | Whether configured project checks passed; prints command results | Commands from `checks.yaml` | `.loam/verification/reports/verify-*.md` and task evidence |

## Examples

```bash
loam status
loam status --json
loam --cwd ./my-project status
loam --cwd ./my-project status --json
```

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Status report rendered, even when health is `needs attention`. |
| `2` | Not initialized, invalid configuration, bad usage, or unexpected error. |

## Related documentation

- [Init](./init)
- [Check](./check)
- [Task](./task)
- [Verify](./verify)
- [Project Maintenance](../guides/project-maintenance)
