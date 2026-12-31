---
title: Overview
description: Global options, command map, JSON output, exit codes, and terminal behavior.
---

# CLI Overview

LOAM is a single command with subcommands. Global options go before the command name.

```text
loam [--cwd PATH] [--json] <command> [options]
```

| Option | Description |
| --- | --- |
| `--cwd PATH` | Project directory. Defaults to the current directory. |
| `--json` | Print one machine-readable JSON envelope and suppress the human layout. |
| `--version` | Show the LOAM version and exit. |
| `--help`, `-h` | Show help and exit. |

Every command also accepts `loam <command> --help` for a short option summary. `loam help <command>` prints the longer explanation of purpose, usage, and how agents should use it.

## Commands

| Command | Use it to | Writes files? |
| --- | --- | --- |
| `loam init` | Create the foundation, entry files, and agent skills. | Yes |
| `loam status` | See health, progress, and the next command. | No |
| `loam task` | Create, list, inspect, and update tasks. | Yes, when creating or updating |
| `loam verify` | Run configured checks and record evidence. | Reports and task evidence |
| `loam check` | Validate the foundation and report issues. | Validation report only |
| `loam sync` | Mirror skills and refresh managed entry blocks. | Yes, unless `--check` |
| `loam help` | Read detailed guidance for a command. | No |

## Typical command flow

1. `loam init` — create the foundation (`--dry-run` to preview).
2. `loam status` — see what exists and the suggested next command.
3. `loam task create --title "..." --acceptance-criteria "..."` — capture work.
4. `loam task update TASK-001 --status active` — start work and move the file to `active/`.
5. `loam verify --task TASK-001` — run configured checks and record evidence on the task.
6. `loam check` — validate foundation structure, links, tasks, features, skills, workflows, and docs.
7. `loam task update TASK-001 --status completed` — complete once evidence exists.
8. `loam sync --check` then `loam sync` — keep skill roots and managed entry blocks aligned.

Each command page explains its options, step-by-step logic, examples, and output.

## Status, check, and verify

These commands answer different questions. They are not interchangeable.

| Question | Command | What it reads | What it writes | Fails on problems? |
| --- | --- | --- | --- | --- |
| Where am I, and what should I do next? | `loam status` | Config, context docs, tasks, state, and the latest report results | Nothing | No, apart from an uninitialized project |
| Is the foundation valid and internally consistent? | `loam check` | Foundation structure, config, tasks, features, skills, workflows, docs, and agent integration | `.loam/reports/validation/check-*.md` | Yes, exit `1` when errors are found |
| Did the configured project checks actually pass? | `loam verify` | `.loam/verification/checks.yaml` and the selected task or changed files | `.loam/verification/reports/verify-*.md` and task evidence | Yes, exit `1` on failed, errored, or timed-out checks |

- **`status` is a read-only orientation summary.** It reports health from the newest check report, task and feature counts, discovery status, the last verification result, attention items, and one suggested next command. It never runs validation, and health is `unchecked` until `loam check` has written a report.
- **`check` is foundation validation.** It runs the built-in validators, prints findings with codes and paths, and writes a validation report. It does not run tests or your configured verification commands and it does not fix files.
- **`verify` executes project checks.** It runs the commands configured in `checks.yaml`, records command output and exit codes in a verification report, and appends evidence to the selected task when `--task` is used.

A typical loop is: run `status` to see where things stand, run `check` after editing foundation files, and run `verify --task ID` before completing a task.

## JSON output

`--json` may be passed globally or on a command. Stdout is a single envelope. Human UI output is suppressed.

```bash
loam --cwd ./project --json status
loam check --json
loam task list --json
loam verify --task TASK-001 --json
```

```json
{
  "command": "status",
  "ok": true,
  "exitCode": 0,
  "data": {},
  "errors": []
}
```

Errors include a stable `code`, a `message`, an optional `hint`, an optional `path`, and the command `exitCode`.

Payloads are location-aware: file and directory references carry project-relative POSIX `path` fields, and commands include a `next` object with the suggested `command` and relevant `path`.

| Command | Added location and guidance fields |
| --- | --- |
| `status` | `project.path`, `foundation.path`, `agents.entrypoints[]`, `discovery.documents[].path`, `tasks.path`, `tasks.templatesPath`, `features.indexPath`, `features.mapsPath`, `verification.checksPath`, `verification.strategyPath`, `verification.reportsPath`, `integrity.reportsPath`, `current.statePath`, `current.handoffsPath`, `reports.directories`, and `next`. |
| `task create`, `task show`, `task update` | `template`, `templatePath`, `featureIndexPath`, `featurePaths[]` (`id`, `path`, `exists`, `inIndex`), `checksPath`, and `next`. `task update` repeats these for `previous`. |
| `task list` | Each item includes `path`. |
| `verify` | `checksPath`, `reportsPath`, `reportPath`, `taskPath` (with `--task`), and `results[].definitionPath`. |
| `check` | Findings include `path` when tied to a file, plus `reportPath` and `next`. |
| `sync` | `foundationPath`, `skillRoots`, `inSyncPaths`, `skillActions[]` and `conflicts[]` with `sourcePath`, `targetPath`, and `paths`, and `entryActions[].path`. |
| `init` | `foundationPath`, `directories`, `conflicts[].path`, skill seed paths, and `reportPath`. |

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Success, or no failures and no pending work for that command. |
| `1` | Conflicts, validation failures, failed, errored, or timed-out verification, or pending work under `sync --check`. |
| `2` | Usage error, invalid configuration, or another structured LOAM error. |

Command pages note the cases that differ, such as `verify` using `2` when verification cannot run.

## Terminal behavior

The human layout respects the terminal width, capped at 88 columns.

| Setting | Effect |
| --- | --- |
| `NO_COLOR` | Disable ANSI color and keep the layout. |
| `LOAM_ASCII=1` | Use ASCII glyphs and a plain `LOAM` title. |
| `LOAM_NO_PROMPT=1` | Never prompt interactively. |
| `LOAM_LIGHT_TERMINAL=1` | Use the light-terminal color fallback. |
| `COLUMNS` | Override layout width. |

When output is piped or is not a terminal, prompts are disabled. Use `--json` when another program needs stable data.

## Related documentation

- [Init](./init)
- [Help](./help)
- [Project Config](../configuration/project-config)
