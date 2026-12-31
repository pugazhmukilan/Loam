---
title: Help
description: Show the longer LOAM command reference from the terminal.
---

# loam help

Read the longer explanation of a command directly in the terminal: what it does, when to use it, and how agents should use it.

Use `loam help` when `--help` is too short. Use `--help` when you need only the option list. Both are read-only and print to the terminal.

## Usage

```bash
loam help <command> [subcommand]
loam <command> --help
loam <command> [subcommand] --help
```

## Two help forms

| Form | What it shows | When to use it |
| --- | --- | --- |
| `loam help <command> [subcommand]` | The longer reference: what it does, when to use it, how agents use it, exit-code notes, and related examples. | When you need the workflow and purpose, not just the flags. |
| `loam <command> --help` / `loam <command> <subcommand> --help` | Short description, option list with metavars, and a few examples. | Quick lookup of flags and argument names. |
| `loam --help` / `loam -h` | Top-level command map. | Choosing which command to run. |

`loam help` does not run the command, write files, or print JSON. To get structured output from a command itself, run that command with `--json`.

## How it works step by step

1. The CLI resolves the command or subcommand name you passed after `help`.
2. It loads that command's long help text: purpose, usage guidance, agent guidance, and exit-code behavior.
3. It renders the same rail-style terminal layout as other commands.
4. It exits `0`. If the command name is unknown, it reports a usage error.

## Example: long help for a command

```bash
loam help verify
```

```text
◆  loam help verify
│
●  What it does
│  Runs verification checks defined in .loam/verification/checks.yaml, captures
│  commands, exit codes, timing, and output according to strategy, and writes a
│  report under .loam/verification/reports/. With --task, selects the checks
│  listed in that task's frontmatter `checks` list (or all enabled checks when
│  the list is empty) and appends a concise evidence entry to the task document.
│  Evidence records real results, including failures.
│
●  When to use it
│  · Before marking a task or feature complete.
│  · After code or configuration changes that need validation.
│  · For a targeted check with --task.
│  · For changed files only with --changed and optionally --base.
│
●  How agents use it
│  Agents read task acceptance criteria and .loam/verification/strategy.md, run
│  loam verify --task ID, inspect failed checks and failure output, fix
│  problems, and rerun. Agents must not claim a check was run unless it appears
│  in verification output or a report. Task evidence is appended even when
│  checks fail so the history is truthful.
│
│  Exit code is 0 when selected checks pass, 1 when a check fails, errors, or
│  times out, and 2 when verification cannot run. Use --json for structured
│  results.
│
◆  loam verify --help
```

## Example: short help for options

```bash
loam verify --help
```

```text
◆  loam verify [options]
│  Run configured verification checks and record evidence.
│
●  Options
│  --task ID   Select checks for a task and record evidence
│  --changed   Run checks for changed files
│  --base REF  Base ref for --changed
│  --json      Print machine-readable JSON
│  --help, -h  Show this help and exit
│
●  Examples
│  loam verify
│  loam verify --task TASK-001
│  loam verify --changed --base main
│
◆  More detail: loam help verify
```

## More examples

```bash
loam help init
loam help status
loam help task
loam help task create
loam help check
loam help verify
loam help sync
```

## Related documentation

- [CLI Overview](./overview)
- [Task](./task)
- [Verify](./verify)
- [Sync](./sync)
