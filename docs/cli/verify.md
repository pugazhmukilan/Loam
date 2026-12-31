---
title: Verify
description: Run configured verification checks and record evidence on reports and tasks.
---

# loam verify

Execute the verification commands configured in `.loam/verification/checks.yaml`, capture what actually happened, and record the result.

`verify` is a **configured command runner with evidence recording**, not a built-in rule validator:

- `loam check` validates LOAM foundation structure, links, tasks, and docs with built-in validators.
- `loam verify` runs the commands *you* configure — tests, lint, type checks, builds, custom scripts, or anything else — and records exit codes, output, and timing.
- `loam status` summarizes state and reads the latest reports; it runs neither command.

"Verification" is broader than testing. Testing is one kind of check you can configure.

## Usage

```bash
loam verify [--task ID] [--changed] [--base REF] [--json]
```

## Where checks are configured

File: `.loam/verification/checks.yaml`

After `loam init` it starts empty:

```yaml
schemaVersion: 1
defaults:
  timeoutMs: 300000
checks: []
```

When project scripts or tooling configuration are detected, init adds commented-out candidate entries (`# - id: ...`, `# enabled: false`) with a suggested level, command, and `appliesTo` globs. They are not active until you uncomment/edit them and set `enabled: true`. When using a coding agent, the verification skill asks the user before adding or enabling candidates and can suggest other check kinds such as unit, integration, or e2e tests when project evidence exists; `loam init` and `loam verify` themselves never prompt or auto-enable checks. Set `verification.configured: true` in `.loam/config/project.yaml` after validating your checks. Use check-only commands, never auto-fix commands.

A configured example:

```yaml
schemaVersion: 1
defaults:
  timeoutMs: 300000

checks:
  - id: tests
    name: Unit tests
    level: unit-testing
    description: Run the test suite.
    command: "pytest -q"
    enabled: true
    appliesTo:
      - "src/**"
      - "tests/**"
    cwd: "."
    timeoutMs: 120000

  - id: lint
    name: Linting
    level: linting
    command: "npm run lint"
    enabled: true
    appliesTo:
      - "src/**"

  - id: build
    name: Build
    level: static-analysis
    command: "npm run build"
    enabled: false
```

| Field | Meaning |
| --- | --- |
| `schemaVersion` | Must be `1`. |
| `defaults.timeoutMs` | Default timeout in milliseconds for checks that do not set their own. |
| `id` | Unique, non-empty check id used by `--task` and reports. |
| `name` | Human-readable name shown in output. |
| `level` | One of the allowed check levels, such as `unit-testing`, `linting`, `type-checking`, `e2e-testing`, or `architecture-validation`. |
| `description` | Optional explanation. |
| `command` | Shell command LOAM executes. |
| `enabled` | Only `true` checks are selected to run. |
| `appliesTo` | File-path glob patterns used by `--changed` selection. |
| `cwd` | Working directory for the command, relative to the project root. Default `.`. |
| `timeoutMs` | Optional positive timeout for this check. |

Before any check is enabled, `loam verify` fails with `NO_CHECKS_ENABLED` and exit code `2`. `loam check` also warns `VERIFICATION_NOT_CONFIGURED` and `VERIFICATION_NO_CHECKS` until project configuration and checks are set up.

## Options and when to use them

| Option | What it does | Use it when |
| --- | --- | --- |
| No scope option | Runs all enabled checks, ignoring `appliesTo`. Disabled checks are shown as skipped. | Full verification after broad edits, before handoff, merge, or release. |
| `--task ID` | Finds the task, reads its frontmatter `checks:` list. If non-empty, only those enabled check ids run. If empty, all enabled checks run. Appends an evidence entry to the task. | Before marking a task complete, or when you want evidence attached to a specific task. |
| `--changed` | Runs enabled checks whose `appliesTo` patterns match files changed in Git. Checks with no `appliesTo` always run as baseline checks. | Fast local loop after editing a few files. |
| `--base REF` | Uses `git diff --name-only REF` to find changed files, and implies `--changed`. | Branch/PR verification against a base ref, e.g. `--base main`. |
| `--json` | Prints the structured result envelope instead of the terminal layout. | CI, scripts, and agents. |
| `--help` | Shows the short option summary. | Quick flag lookup. |
| `--cwd PATH` | Global option placed before the command; selects the project directory. | `loam --cwd ./my-project verify` |

Rules and errors:

- `--task` cannot be combined with `--changed` or `--base` → `USAGE_ERROR`, exit `2`.
- `--base` without `--changed` enables changed-file mode.
- `--changed` / `--base` require a Git repository. Missing Git → `NOT_GIT_REPOSITORY`, `GIT_UNAVAILABLE`, or `GIT_ERROR`, exit `2`.
- Unknown task id → `TASK_NOT_FOUND`.
- Task `checks:` contains an id not present in `checks.yaml` → `CHECK_NOT_FOUND`, exit `2`.
- Invalid `checks.yaml` (wrong schema version, empty/duplicate id, invalid level, empty command, non-positive timeout) → `CONFIG_INVALID`, exit `2`.

## How it works step by step

1. **Resolve the project root** and load/validate `.loam/verification/checks.yaml`.
2. **Check enabled checks exist.** No enabled check → `NO_CHECKS_ENABLED`, no report written, exit `2`.
3. **Determine scope** from options: `all`, `task`, or `changed`.
4. **Select checks** for the scope (details below).
5. **Execute selected checks sequentially in `checks.yaml` order.** Each command runs through the shell in its `cwd`, with stdin closed and a timeout.
6. **Capture results.** Record command, exit code, duration, stdout, stderr (each stdout/stderr truncated to 16 KB), errors, and skip reasons. A timeout kills the process tree.
7. **Determine overall result.** `failed` if any executed check is `failed`, `error`, or `timeout`; otherwise `passed`. Skipped checks do not fail verification, and later checks still run after an earlier failure.
8. **Write the report** to `.loam/verification/reports/verify-<timestamp>.md`.
9. **Record task evidence** if `--task` was used, even when checks fail.
10. **Print the result** and exit with `0` (passed), `1` (failed), or `2` (could not run).

## Scope logic in detail

### Default: all enabled checks

Runs every check with `enabled: true`. Checks with `enabled: false` appear as `skipped` with reason `disabled`. `appliesTo` is ignored.

### `--task ID`

1. Find the task by id, case-insensitively.
2. Read its frontmatter `checks:` list:

   ```yaml
   ---
   id: TASK-001
   title: Add login validation
   checks:
     - tests
     - lint
   ---
   ```

3. If the list is non-empty, run only enabled checks whose ids are in that list. Other checks are skipped with `not selected by task checks`.
4. If the list is empty (`checks: []`), run all enabled checks.
5. Append an evidence bullet to the task's `## Verification Evidence` section with timestamp, result, counts, and a relative link to the report.

`--task` selection uses the task's `checks:` list, not `appliesTo`. To narrow verification for a task, list the relevant check ids in the task frontmatter. For example, with `checks.yaml` defining `tests` and `lint`, a task with `checks: [lint]` runs lint and skips tests.

### `--changed` and `--base REF`

1. Compute changed files from Git:
   - With `--base REF`: `git diff --name-only REF` plus untracked files.
   - Without `--base`: unstaged changes, staged changes, and untracked files (`git ls-files --others --exclude-standard`).
2. For each enabled check:
   - No `appliesTo` → always runs (baseline check).
   - Otherwise it runs only if any changed file path matches any pattern in `appliesTo` (glob matching such as `src/**`, `tests/**`, `docs/**`, or a directory ending in `/`).
   - No match → skipped with `not in scope for changed files`.
3. If no changed files are detected, only baseline checks without `appliesTo` run, and the report notes that no changed files were found.

`--changed` only filters which configured checks run. It does not inspect file content, analyze links, or narrow the command itself. If the `tests` check command is `pytest -q`, the whole command runs when selected.

## Check statuses

| Status | Meaning |
| --- | --- |
| `passed` | Command exited `0`. |
| `failed` | Command exited non-zero. |
| `error` | Command could not start or an execution exception occurred. |
| `timeout` | Command exceeded its timeout; the process tree was killed. |
| `skipped` | Check was disabled or not selected for the current scope. |

The human view and JSON use `skipped`; the Markdown report table renders skipped checks as `Not Required`.

## Human output

Passing example:

```bash
loam verify
```

```text
◆  loam verify · my-project
│
●  Checks
│  ✓ Unit tests  passed
│  ✓ Linting  passed
│  ○ Build  skipped
│    disabled
│
●  Summary
│  2 executed · 2 passed · 0 failed · 1 skipped · 0.1s
│
◆  Verification passed
    Report  .loam/verification/reports/verify-20261230-061333Z.md
    Next    loam status
```

Task-scoped example:

```bash
loam verify --task TASK-001
```

```text
◆  loam verify · my-project
│
●  Checks
│  Task  TASK-001
│  Scope  task
│  ○ Unit tests  skipped
│    not selected by task checks
│  ✓ Linting  passed
│  ○ Build  skipped
│    disabled
│
●  Summary
│  1 executed · 1 passed · 0 failed · 2 skipped · 0.1s
│
◆  Verification passed
    Report  .loam/verification/reports/verify-20261230-061342Z.md
    Next    loam task update TASK-001 --status completed
```

When verification passes and a task was selected, `Next` suggests completing that task. Without a task it suggests `loam status`.

When a check fails, errors, or times out:

- The check line shows its failure reason or exit code.
- A `Failure output` section shows the last 20 lines of combined stdout/stderr for each failed check.
- Closing becomes `Verification failed`.
- `Next` becomes `loam verify` so you can rerun after fixing.

## Report file

Reports are written to:

```text
.loam/verification/reports/verify-<timestamp>.md
```

Frontmatter contains:

- `report: verify`
- `generatedAt`
- `result: passed|failed`
- `scope: all|task|changed`
- `counts`: `executed`, `passed`, `failed`, `skipped`
- `checks[]`: `id`, `name`, `level`, `status`, `exitCode`, `durationMs`, optional `skipReason` and `error`
- Optional `task` and `base`

Body contains a summary, a results table, and per-check details: command, working directory, exit code, duration, stdout, and stderr.

## Task evidence

With `--task ID`, `verify` appends an entry to the task's `## Verification Evidence` section after writing the report:

```markdown
- 2026-12-30T06:13:42Z: Verification passed (executed 1, passed 1, failed 0, skipped 2). Report: [verify-20261230-061342Z.md](../../verification/reports/verify-20261230-061342Z.md)
```

Evidence is appended even when verification fails, so task history stays truthful. It also satisfies the completion guard used by `loam task update ID --status completed`.

## JSON output

`loam verify --json` returns one envelope. `data` includes:

- `status` and `result`
- `scope`, `generatedAt`, `durationMs`
- `counts` (`executed`, `passed`, `failed`, `skipped`)
- `results[]` with `id`, `name`, `level`, `status`, `passed`, `command`, `cwd`, `exitCode`, `durationMs`, `stdout`, `stderr`, `definitionPath`, and optional `error`/`skipReason`
- `changedFiles`, `notes`
- `checksPath`, `reportsPath`
- Optional `reportPath`, `task`, `taskPath`, `base`

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Verification ran and no executed check failed. |
| `1` | At least one check failed, errored, or timed out. |
| `2` | Verification could not run: invalid config, no enabled checks, invalid task or check id, bad usage, or Git failure. |

## Examples

```bash
loam verify
loam verify --task TASK-001
loam verify --task TASK-001 --json
loam verify --changed
loam verify --changed --base main
loam verify --changed --base origin/main --json
```

When using `verify` inside `loam check` expectations, configure checks first, validate them, set `verification.configured: true` in `.loam/config/project.yaml`, and then use `verify --task ID` before completing tasks.

## Related documentation

- [Verification Checks](../configuration/verification-checks)
- [Verification Guide](../guides/verification)
- [Check](./check)
- [Status](./status)
- [Task](./task)
