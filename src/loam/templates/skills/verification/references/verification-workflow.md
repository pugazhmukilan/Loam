# Verification Workflow Reference

Use this reference to choose and execute verification scope consistently.

## Selecting Scope

| Situation | Command | Notes |
| --- | --- | --- |
| Task lists specific checks | `loam verify --task TASK-NNN` | Runs only the listed check IDs and attaches evidence to the task. |
| Task has no specific checks | `loam verify --task TASK-NNN` | Runs all enabled checks and attaches evidence to the task. |
| Small diff, fast feedback | `loam verify --changed` | Runs baseline checks plus checks whose `appliesTo` matches changed files. |
| Comparing against another ref | `loam verify --changed --base origin/main` | Uses Git changes between the base ref and the working tree. |
| Broad or release-level change | `loam verify` | Runs every enabled check in configuration order. |

`--task` and `--changed` are mutually exclusive.

## Interpreting Results

- `passed`: exit code 0. Include the check in evidence.
- `failed`: non-zero exit. Blocks completion; inspect output excerpt, fix cause, re-run.
- `error`: process could not launch. Treat as failure and report the launch problem.
- `timeout`: process tree was killed after the configured timeout. Treat as failure.
- `skipped`: disabled, not in scope, or baseline not applicable. Never count as passed.

## Rules

- If no checks are enabled, `loam verify` exits with a configuration error. Follow [quality-check setup](quality-checks.md) to ask the developer whether to enable detected candidates or add checks; do not substitute an unverified claim of success.
- If `--changed` finds no changed files, only baseline checks run. State this explicitly.
- Reports are written to `{{ foundation.root }}/verification/reports/` and must be linked in evidence.
- Report generation, reports, and task files must not contain secrets or sensitive command output.

## Evidence Checklist

- [ ] Exact command and scope.
- [ ] Task ID if applicable.
- [ ] Report path.
- [ ] Passed, failed, error, timeout, and skipped counts.
- [ ] Failure excerpts and remaining unverified behavior, if any.
