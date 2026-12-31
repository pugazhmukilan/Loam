---
title: Verification Checks
description: The checks.yaml schema LOAM uses to run project verification commands.
---

# Verification Checks

`loam verify` reads `.loam/verification/checks.yaml`. This file is the single source of truth for what `verify` runs.

`loam init` creates the file with `checks: []` plus commented, disabled candidate entries when project scripts or tooling configuration are detected. Commented entries are inactive and `loam verify` never runs them. Candidates include a unique `id`, `name`, `level`, exact check-only `command`, `enabled: false`, and `appliesTo` globs where applicable.

Tool configuration files created by the project (for example `ruff.toml`, `eslint.config.js`, `.prettierrc`, `tsconfig.json`, `mypy.ini`, or `analysis_options.yaml`) remain owned by the project and are not edited by LOAM. LOAM only uses their presence as detection evidence. An empty or unconfigured project gets no guessed candidates. When an agent configures verification, the verification skill asks the user before enabling candidates or adding checks. Add or enable checks and set `enabled: true` on each one you want to run.

A fresh file looks like:

```yaml
schemaVersion: 1
defaults:
  timeoutMs: 300000
checks: []
```

Until at least one check has `enabled: true`, `loam verify` fails with `NO_CHECKS_ENABLED` and exit code `2`. After validating your checks, set `verification.configured: true` in `.loam/config/project.yaml` so `loam check` stops warning `VERIFICATION_NOT_CONFIGURED`.

## Init candidates

Candidate generation is deterministic and read-only against project tooling. It recognizes detected package scripts plus common config signals such as Ruff, Flake8, Pylint, ESLint, Prettier, TypeScript, mypy, pyright, golangci-lint, Clippy, rustfmt, and Flutter analyze. It omits a candidate when the signal is ambiguous, never installs a tool, and does not add duplicate Node candidates when a matching package script already exists.

The verification skill owns the confirmation flow: show detected candidates to the user, suggest other relevant check kinds when project evidence exists (for example `unit-testing` when test files exist but no test check is configured), enable or add only approved checks, validate the command launches, then set `verification.configured: true` and run `loam verify`. Unit test files show that a test check may be useful, but without a runner config or script the exact command is uncertain; the skill asks the user instead of guessing. The agent edits `checks.yaml` after approval; `loam init` and `loam verify` never add or enable checks interactively. Declining leaves candidates disabled.

## Minimal configured file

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
```

## Fields

| Field | Meaning |
| --- | --- |
| `schemaVersion` | Schema version. Must be `1`. |
| `defaults.timeoutMs` | Timeout used when a check does not set its own. Default is `300000` (5 minutes). |
| `id` | Stable unique check id. Used by task `checks:` lists and reports. |
| `name` | Human-readable name shown in output. |
| `level` | Check level from the list below. |
| `description` | Short explanation. |
| `command` | Shell command LOAM runs. |
| `enabled` | When false, the check is not selected to run. |
| `appliesTo` | Path patterns used by `loam verify --changed`. Not used by `--task`. |
| `cwd` | Working directory relative to the project. Default is `.`. |
| `timeoutMs` | Optional positive timeout in milliseconds for this check. |

## Levels

`static-analysis`, `formatting`, `linting`, `type-checking`, `unit-testing`, `integration-testing`, `runtime-testing`, `e2e-testing`, `regression-testing`, and `architecture-validation`.

## Selection rules

| Command | Selection logic |
| --- | --- |
| `loam verify` | Runs every check with `enabled: true`, ignoring `appliesTo`. Disabled checks are shown as skipped (`disabled`). |
| `loam verify --task ID` | Reads the task frontmatter `checks:` list. If non-empty, runs enabled checks whose ids are listed; others are skipped (`not selected by task checks`). If the list is empty, runs all enabled checks. Appends evidence to the task. |
| `loam verify --changed` | Runs enabled checks with no `appliesTo` (baseline), plus enabled checks where at least one `appliesTo` pattern matches a file changed in Git. Other checks are skipped (`not in scope for changed files`). |
| `loam verify --changed --base REF` | Same as `--changed`, using `git diff --name-only REF` (plus untracked files) to determine changed files. |

Notes:

- `appliesTo` uses glob matching (`fnmatch` and path matching). A trailing `/` is treated as `/**`. Examples: `src/**`, `tests/**`, `docs/**`, `package.json`.
- `--changed` selects whole checks. It does not narrow the command itself; if `pytest -q` is selected, the whole command runs.
- If `--changed` finds no changed files, only checks without `appliesTo` run.
- `--task` and `--changed`/`--base` are mutually exclusive.
- Git is required for `--changed`/`--base`.

## Example: task selection

Task frontmatter:

```yaml
---
id: TASK-001
title: Add login validation
checks:
  - lint
---
```

`loam verify --task TASK-001` runs the `lint` check and skips `tests` with `not selected by task checks`. If the task had `checks: []`, both `tests` and `lint` would run.

## Example: changed-file selection

```yaml
checks:
  - id: tests
    name: Unit tests
    level: unit-testing
    command: "pytest -q"
    enabled: true
    appliesTo: ["src/**", "tests/**"]

  - id: lint
    name: Linting
    level: linting
    command: "npm run lint"
    enabled: true
    appliesTo: ["src/**"]

  - id: docs-links
    name: Documentation links
    level: architecture-validation
    command: "python scripts/check_links.py"
    enabled: true
    appliesTo: ["docs/**", "**/*.md"]
```

| Changed files | Checks that run |
| --- | --- |
| `src/auth.py` | `tests`, `lint` |
| `docs/guide.md` | `docs-links` |
| `README.md` | `docs-links` |
| no changed files | only checks without `appliesTo` |

## How verification runs

1. Validate `schemaVersion`, defaults timeout, unique non-empty ids, levels, commands, and timeouts.
2. Confirm at least one check is enabled.
3. Select checks for the scope.
4. Run each selected check sequentially in its `cwd` with a timeout, capturing exit code, output (16 KB per stream), and duration.
5. Mark `passed` on exit code 0, `failed` on non-zero exit, `timeout`, `error`, or `skipped`.
6. Overall result is `failed` if any executed check failed, errored, or timed out; otherwise `passed`.
7. Write `.loam/verification/reports/verify-<timestamp>.md` and, for `--task`, append evidence to the task.

## Related documentation

- [Verify](../cli/verify)
- [Verification](../guides/verification)
- [Configuration Overview](./overview)
