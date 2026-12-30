---
title: Quick Start
description: Initialize a repository, inspect it, track a task, and record verification evidence.
---

# Quick Start

Use this sequence on a repository where you want a LOAM foundation.

## Install the CLI

```bash
pip install loam-foundation
```

See [Installation](./installation) for `pipx`, `uv tool`, and source-checkout options.

## Preview, then initialize

```bash
loam init --dry-run
loam init
```

`--dry-run` prints the plan and writes nothing. A normal `loam init` creates `.loam/`, seeds starter content, and connects enabled agent entry points. Run it again later to restore missing foundation files. Existing matching files stay unchanged. Differing files are reported as conflicts and are not overwritten silently.

## See where the project stands

```bash
loam status
loam check
```

`status` is read-only. `check` validates the foundation and writes a validation report under `.loam/reports/validation/`.

## Track a piece of work

```bash
loam task create --title "Add login validation" --priority high \
  --acceptance-criteria "Invalid tokens are rejected with 401" \
  --acceptance-criteria "Valid tokens still succeed"
loam task list
loam task show TASK-001
loam task update TASK-001 --status active
```

Task files live under `.loam/tasks/`. IDs are allocated automatically and are not reused. `--acceptance-criteria` is optional and seeds the task's definition of done as checklist items.

## Verify, then complete

`loam verify` needs at least one enabled check in `.loam/verification/checks.yaml`. The generated file includes commented examples and candidate checks discovered from the project. Enable the checks you want, then run:

```bash
loam verify --task TASK-001
loam task update TASK-001 --status completed
```

An active or blocked task cannot move to `completed` without verification evidence unless you pass `--force`. Prefer a real `loam verify --task` run. Evidence is appended even when checks fail, so the task history stays truthful.

## What the agent reads

After initialization, agents start at `AGENTS.md`. That file is a short entry point into `.loam/`: context, tasks, workflows, verification strategy, and skills. Claude and GitHub Copilot also receive managed blocks that point back to `AGENTS.md`.

## Related documentation

- [Init](../cli/init)
- [Task](../cli/task)
- [Verify](../cli/verify)
- [Verification Checks](../configuration/verification-checks)
