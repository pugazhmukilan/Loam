---
title: Verification
description: Configure checks, attach them to a task, and treat the recorded evidence as the result.
---

# Verification

LOAM verification is a record of commands that ran. It is not a claim an agent adds at the end of a summary.

- `loam check` validates the LOAM foundation with built-in validators (structure, links, tasks, features, docs).
- `loam verify` runs your configured project commands (tests, lint, build, scripts) and records evidence.
- `loam status` summarizes state and the latest results without running either command.

## Set up checks

Edit `.loam/verification/checks.yaml`. Init creates it with `checks: []` and commented examples/candidates. To make verification usable:

1. Add or uncomment checks you trust.
2. Set `enabled: true` on each check to run.
3. Set `appliesTo` patterns for checks that should participate in `loam verify --changed`.
4. Set `timeoutMs` when the default five minutes is wrong.
5. After validating the commands, set `verification.configured: true` in `.loam/config/project.yaml`.

```yaml
schemaVersion: 1
defaults:
  timeoutMs: 300000
checks:
  - id: tests
    name: Unit tests
    level: unit-testing
    command: "pytest -q"
    enabled: true
    appliesTo:
      - "src/**"
      - "tests/**"
```

Read `.loam/verification/strategy.md` for the project's own notes on what must pass. The strategy document is guidance; `checks.yaml` is what `loam verify` executes.

## Run it

```bash
loam verify
loam verify --task TASK-001
loam verify --changed
loam verify --changed --base main
```

- `loam verify` runs every enabled check.
- `loam verify --task TASK-001` runs the enabled checks listed in the task's frontmatter `checks:` list; if that list is empty, it runs all enabled checks. It also appends an evidence entry to the task.
- `loam verify --changed` runs enabled checks whose `appliesTo` patterns match files changed in Git, plus checks without `appliesTo`.
- `--base REF` compares the working tree against that Git ref (plus untracked files) and implies `--changed`.

Reports are written to `.loam/verification/reports/`. With `--task`, evidence is appended even when checks fail.

## Close the task

When the relevant checks have passed and the evidence entry is on the task, mark it complete:

```bash
loam task update TASK-001 --status completed
```

If evidence is missing, the update is refused. `--force` bypasses that guard and should be used only when a person explicitly asks for it.

Exit code `1` means a selected check failed, errored, or timed out. Fix the project and run `verify` again. Exit code `2` means verification did not run, which is different from a failed test.

## Related documentation

- [Verify](../cli/verify)
- [Verification Checks](../configuration/verification-checks)
- [Task](../cli/task)
- [Check](../cli/check)
