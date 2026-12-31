---
title: Check
description: Validate foundation structure, references, tasks, features, skills, and agent integration.
---

# loam check

Run LOAM's built-in foundation validators and report issues with stable codes, messages, paths, and hints.

`check` is the **rule validator** of the three read/verify commands:

- `loam status` is a read-only dashboard; it reads the newest check report but does not run validation.
- `loam check` runs the built-in validators against the foundation itself and writes a validation report.
- `loam verify` runs your configured project commands (tests, lint, build, scripts) and records verification evidence.

`check` does not run tests or commands from `checks.yaml`. It does not fix files. Read the reported codes and paths, edit the files, and run `check` again.

## Usage

```bash
loam check [--json]
```

## Options

| Option | What it does | Example |
| --- | --- | --- |
| No option | Runs all validation categories, prints the terminal summary and issues, and writes a report. | `loam check` |
| `--json` | Returns one machine-readable envelope with status, summary, categories, findings, report path, and `next`. | `loam check --json` |
| `--cwd PATH` | Global option placed before the command; selects the project directory. | `loam --cwd ./my-project check` |
| `--help` | Shows the short option summary. | `loam check --help` |

## How it works step by step

1. **Resolve the project** and load `.loam/config/foundation.yaml`, `.loam/config/project.yaml`, and `.loam/verification/checks.yaml`. Configuration load errors are captured as findings rather than crashing the validator loop immediately.
2. **Run each validator in fixed order:**
   - `structure` → **Structure**
   - `configuration` → **Configuration**
   - `instruction-references` → **Instruction References**
   - `agent-integration` → **Agent Integration**
   - `task-documents` → **Task Documents**
   - `feature-maps` → **Feature Maps**
   - `skills` → **Skills**
   - `workflows` → **Workflows**
   - `documentation` → **Documentation**
3. **Collect findings.** Each finding has a severity (`error`, `warning`, `info`), a stable code, a message, and optional `path` and `hint`. If a validator throws unexpectedly, LOAM records `CHECK_VALIDATOR_ERROR` instead of crashing.
4. **Aggregate the report.** A category fails if it has any `error` finding. The overall result is `failed` if any error exists anywhere; otherwise `passed` (warnings and info do not fail).
5. **Write a validation report** to `.loam/reports/validation/check-<timestamp>.md` with frontmatter (`report: check`, `generatedAt`, `result`, counts, per-category stats) and body summary plus issue details.
6. **Print the result.** Human output lists categories, issues, counts, report path, and `Next`; JSON output returns the same data as a structured envelope.
7. **Exit.** `0` when passed, `1` when any error exists.

## What each category checks

| Category | Validates |
| --- | --- |
| Structure | Required foundation files and directories exist. |
| Configuration | `foundation.yaml`, `project.yaml`, and `checks.yaml` load and match their schemas. |
| Instruction References | Required foundation references and linked instruction and reference files exist. |
| Agent Integration | Agent entry blocks, enabled adapters, entrypoints, and skill roots are consistent. |
| Task Documents | Task frontmatter, required sections, IDs, feature references, and status/folder placement. |
| Feature Maps | Feature index entries, map files, IDs, and links are consistent. |
| Skills | Skill files, folders, and required structure are valid. |
| Workflows | Workflow documents are valid and reference existing files. |
| Documentation | Documentation links, documentation index, duplicate headings, context frontmatter, and pending markers. |

## Status, check, and verify compared

| Command | Purpose | Runs validators or commands? | Writes files? |
| --- | --- | --- | --- |
| `loam status` | Orientation summary and next command | No | No |
| `loam check` | Foundation validation | Built-in validators | Validation report only |
| `loam verify` | Project verification | Commands from `checks.yaml` | Verification report and task evidence |

`status` reports health from the newest `check` report, so run `check` again after foundation changes. `verify` is separate and requires configured checks.

## Example: passing check with warnings

```bash
loam check
```

```text
◆  loam check · my-project
│
●  Categories
│  ✓ Structure                   ✓ Configuration
│  ✓ Instruction References      ✓ Agent Integration
│  ✓ Task Documents              ✓ Feature Maps
│  ✓ Skills                      ✓ Workflows
│  ✓ Documentation
│
●  Issues (7)
│  ○ [VERIFICATION_NOT_CONFIGURED] Verification is not marked as configured in
│    project.yaml (verification.configured: false).
│  ○ [DISCOVERY_PENDING] Architecture documentation is pending
│    (context/architecture.md)
│
●  Summary
│  9 passed · 0 failed · 7 warnings
│
◆  Check passed
    Report  .loam/reports/validation/check-20261230-061038Z.md
    Next    loam status
```

Warnings (`○`) are listed but do not fail the run. The command exits `0` and `status` can report `healthy` if there are no attention items. The issue list above is abbreviated: a fresh foundation reports seven warnings—both verification setup warnings plus pending markers for architecture, constraints, conventions, glossary, and project overview.

## Example: failing check

A task references a feature id that is not in `feature-index.md`:

```text
◆  loam check · my-project
│
●  Categories
│  ✓ Structure
│  ✓ Configuration
│  ✓ Instruction References
│  ✓ Agent Integration
│  ✗ Task Documents
│    [TASK_UNKNOWN_FEATURE] Task `TASK-001` references unknown feature ID
│    `FEAT-001`.
│  ✓ Feature Maps
│  ✓ Skills
│  ✓ Workflows
│  ✓ Documentation
│
●  Issues (8)
│  ○ [VERIFICATION_NOT_CONFIGURED] Verification is not marked as configured in
│    project.yaml (verification.configured: false).
│  ○ [VERIFICATION_NO_CHECKS] No verification checks are configured in
│    checks.yaml.
│  ✗ [TASK_UNKNOWN_FEATURE] Task `TASK-001` references unknown feature ID
│    `FEAT-001`.
│    path: .loam/tasks/active/TASK-001.md
│    hint: Add the feature to features/feature-index.md or correct the
│    reference.
│  ○ [DISCOVERY_PENDING] Architecture documentation is pending
│    (context/architecture.md)
│
●  Summary
│  8 passed · 1 failed · 7 warnings
│
◆  Check failed
    Report  .loam/reports/validation/check-20261230-061109Z.md
    Next    loam check
```

Errors (`✗`) show code, message, path, and hint. The command exits `1`, and `status` health becomes `needs attention` until the issue is fixed and `check` passes again. The issue list above is also abbreviated: the full run reports eight findings—seven warnings plus the single error.

## Report and JSON output

Report path: `.loam/reports/validation/check-<timestamp>.md`

Frontmatter includes `report: check`, `generatedAt`, `result`, `counts` (`errors`, `warnings`, `info`), and per-category status/counts. Body includes the console summary and an `Issue Details` section with codes, paths, and hints.

`loam check --json` returns an envelope whose `data` contains:

- `status`, `checkedAt`, `reportPath`
- `summary` (`errors`, `warnings`, `info`)
- `categories[]` with `name`, `displayName`, `status`, `summary`, and `findings[]` (`category`, `severity`, `code`, `message`, optional `path` and `hint`)
- `next` (`command`, `path`)

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Validation passed. Warnings may still be reported. |
| `1` | Validation failures (errors) were found. |
| `2` | Invalid invocation, project not initialized, or check could not run. |

## Examples

```bash
loam check
loam check --json
loam --cwd ./my-project check
```

## Related documentation

- [Status](./status)
- [Verify](./verify)
- [Sync](./sync)
- [Project Maintenance](../guides/project-maintenance)
