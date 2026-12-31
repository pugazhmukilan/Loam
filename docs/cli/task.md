---
title: Task
description: Create, list, inspect, and update Markdown tasks in the LOAM foundation.
---

# loam task

Manage Markdown task files in `.loam/tasks/`. Tasks move through `backlog`, `active`, `blocked`, and `completed`. Blocked tasks remain in the active folder with status `blocked`. Task ids are allocated automatically.

Run `loam task <subcommand> --help` for a short option list. Global options such as `--cwd PATH` go before the command: `loam --cwd ./my-project task list`.

| Subcommand | What it does | Writes files? |
| --- | --- | --- |
| `loam task create` | Allocate the next task id and create a task from a template. | Yes, creates a `.md` file |
| `loam task list` | List tasks, optionally filtered by status, priority, or feature. | No |
| `loam task show ID` | Show one task's metadata and Markdown sections. | No |
| `loam task update ID` | Change fields, features, and status; move the file when the folder changes. | Yes |

## How tasks are stored

Each task is a Markdown file with YAML frontmatter in one of three folders:

| Status | Folder |
| --- | --- |
| `backlog` | `.loam/tasks/backlog/` |
| `active` | `.loam/tasks/active/` |
| `blocked` | `.loam/tasks/active/` |
| `completed` | `.loam/tasks/completed/` |

Example file `.loam/tasks/backlog/TASK-001.md`:

```markdown
---
id: TASK-001
title: Add login validation
status: backlog
priority: high
created: '2026-12-30T06:09:42Z'
updated: '2026-12-30T06:09:42Z'
features: []
dependsOn: []
checks: []
template: default
---

# TASK-001: Add login validation

## Acceptance Criteria

- [ ] Invalid tokens are rejected with 401
- [ ] Valid tokens still succeed
```

The frontmatter is the task's metadata and is what list filters and status counts read. The body is Markdown copied from the template in `.loam/tasks/templates/`.

Task ids are allocated by scanning every existing task file in `backlog`, `active`, and `completed`, finding the highest numeric suffix in either the filename or frontmatter `id`, and adding one. `task.idPrefix` and `task.idPadding` in `foundation.yaml` control the format. Do not rename or move task files by hand.

`task list` skips files whose frontmatter cannot be parsed. `task show` reports `TASK_NOT_FOUND` for those ids. Run `loam check` to report invalid task files with codes and paths.

## loam task create

```bash
loam task create [--title TEXT] [--priority LEVEL] [--status STATUS]
                 [--acceptance-criteria TEXT]... [--feature FEATURE]...
                 [--light] [--json]
```

Create a task in the backlog or active folder. The default title is `Untitled Task`, the default priority is `medium`, and the default status is `backlog`.

| Option | Description |
| --- | --- |
| `--title TEXT` | Task title. |
| `--priority LEVEL` | `low`, `medium`, `high`, or `critical`. |
| `--status STATUS` | Initial status: `backlog` or `active`. |
| `--acceptance-criteria TEXT` | Optional criterion for the task's `Acceptance Criteria` section. Repeat the option or pass multiple lines for more than one criterion. Plain lines become `- [ ]` checklist items; existing checkbox items are preserved. |
| `--feature FEATURE` | Link a feature id such as `FEAT-001`. Repeat to link more than one. |
| `--light` | Use the smaller task template. |
| `--json` | Print machine-readable output. |

Pass `--acceptance-criteria` when the definition of done is already known so the task captures it from creation; the criteria are written into both the default and `--light` templates in place of the placeholder. Without it, the template placeholder remains for later editing.

Creating a task does not start the implementation. Read it with `loam task show`, complete any acceptance criteria and verification notes, and move it to `active` when work begins.

### How create works step by step

1. Validate `--status` (`backlog` or `active` only) and `--priority`.
2. Load foundation config and the feature index; unknown `--feature` ids produce warnings but the task is still created.
3. Allocate the next id by scanning existing task files for the highest `PREFIX-N` number and adding one.
4. Build frontmatter: `id`, `title`, `status`, `priority`, `created`, `updated`, `features`, `dependsOn`, `checks`, and `template`.
5. Read the chosen template (`task-default.md` or `task-light.md`); if `--acceptance-criteria` is provided, replace the `Acceptance Criteria` section with normalized checklist items.
6. Write the file exclusively into `backlog/` or `active/`. If the destination already exists, fail with `TASK_DESTINATION_EXISTS`.

Example:

```bash
loam task create --title "Add login validation" --priority high \
  --acceptance-criteria "Invalid tokens are rejected with 401" \
  --acceptance-criteria "Valid tokens still succeed"
```

Example output:

```text
◆  loam task create · my-project
│
●  Task created
│  TASK-001  Add login validation
│  status backlog · priority high · .loam/tasks/backlog/TASK-001.md · 13
│  sections
│
◆  Task TASK-001 ready
    Next    loam task show TASK-001
```

The output shows the allocated id, status, priority, file path, and number of template sections. In the human output, `Next` points to `loam task show TASK-001`. With `--json`, `next` is status-aware: a backlog task points to `loam task update TASK-001 --status active`, active or blocked tasks point to `loam verify --task TASK-001`, and completed tasks point to `loam status`. The JSON payload also includes `featurePaths`.

## loam task list

```bash
loam task list [--status LIST] [--priority LEVEL] [--feature FEATURE] [--json]
```

List tasks in a stable order. Filter with a comma-separated status list, one priority, or a feature id.

| Option | Filter behavior |
| --- | --- |
| `--status LIST` | Comma-separated statuses, for example `backlog,active`. Valid values are `backlog`, `active`, `blocked`, and `completed`. |
| `--priority LEVEL` | Exact priority match: `low`, `medium`, `high`, or `critical`. |
| `--feature FEATURE` | Case-insensitive match against the task frontmatter `features` list. |

Filters read frontmatter values, not folder names. When several filters are provided, a task must match all of them. Results are sorted by status order (`backlog`, `active`, `blocked`, `completed`) and then by task id. Invalid filter values fail with a structured error.

Examples:

```bash
loam task list
loam task list --status backlog,active --priority high
loam task list --feature FEAT-001 --json
```

Example filter output:

```bash
loam task list --status blocked
```

```text
◆  loam task list · my-project
│
●  Blocked
│  TASK-001  Add login validation · high · 2026-12-30T06:09:52Z
│
◆  1 tasks
    Next    loam task show TASK-001
```

Task lines show the id, title, priority, and last updated timestamp. Use `--json` when another program needs the list; each item includes `id`, `title`, `status`, `priority`, `updated`, `features`, `dependsOn`, and `path`.

## loam task show

```bash
loam task show ID [--json]
```

Show one task's metadata and Markdown sections. The id is the argument, for example `TASK-001`. Lookup is case-insensitive and matches the frontmatter `id` or the filename.

How lookup works:

1. Walk `backlog/`, `active/`, and `completed/` task files in order.
2. Skip files starting with `.` or `_`, and skip files with invalid frontmatter.
3. Compare the requested id case-insensitively to frontmatter `id` and the filename stem.
4. Return the first match; if none exists, fail with `TASK_NOT_FOUND` and hint to run `loam task list`.

Use `--json` to include the full frontmatter (`meta`), Markdown `body`, location fields (`templatePath`, `featureIndexPath`, `featurePaths`, `checksPath`), and `next` command.

Example:

```bash
loam task show TASK-001
```

```text
◆  loam task show · my-project
│
●  Task
│  TASK-001  Add login validation
│  Status    backlog
│  Priority  high
│  Location  .loam/tasks/backlog/TASK-001.md
│
●  Acceptance Criteria
│  ○ Invalid tokens are rejected with 401
│  ○ Valid tokens still succeed
│
◆  Task TASK-001
    Next    loam task update TASK-001 --status active
```

## loam task update

```bash
loam task update ID [--title TEXT] [--priority LEVEL] [--status STATUS]
                    [--feature OPERATION]... [--force] [--json]
```

Update fields and move the file when the status changes.

| Option | Description |
| --- | --- |
| `--title TEXT` | New title. |
| `--priority LEVEL` | `low`, `medium`, `high`, or `critical`. |
| `--status STATUS` | `backlog`, `active`, `blocked`, or `completed`. |
| `--feature OPERATION` | `add:ID` or `remove:ID`. Repeat for several changes. |
| `--force` | Bypass the completion evidence guard. |
| `--json` | Print machine-readable output. |

Status changes move the file between folders:

- `backlog` → `.loam/tasks/backlog/`
- `active` and `blocked` → `.loam/tasks/active/`
- `completed` → `.loam/tasks/completed/`

An active or blocked task cannot move to `completed` without verification evidence, unless `--force` is set. Verification evidence is a non-empty `Verification Evidence` section or a passing verify report for that task. Prefer `loam verify --task ID` first. Do not move task files by hand and do not rewrite frontmatter to change status.

### How update works step by step

1. Find the task by id using the same lookup as `task show`.
2. Validate requested changes: non-empty title, valid priority, valid status, and valid `--feature add:ID` / `remove:ID` operation syntax.
3. Fail with `TASK_NO_CHANGES` if no change option was provided.
4. If moving to `completed` without `--force`, require completion evidence; otherwise fail with `COMPLETION_BLOCKED`.
5. Rewrite frontmatter with the changes and refreshed `updated` timestamp.
6. Compute the target folder from the resulting status. If the folder changes, write the new file exclusively and then remove the old file; if the destination exists, fail with `TASK_DESTINATION_EXISTS`.
7. Return the before/after task details; JSON output includes both plus `next`.

Feature operations change only the task's frontmatter `features:` list. `task update` does not edit `feature-index.md` or validate unknown feature IDs; run `loam check` to catch unknown feature references.

Example:

```bash
loam task update TASK-001 --status active
```

```text
◆  loam task update · my-project
│
●  Task updated
│  TASK-001  Add login validation
│  status  backlog -> active
│  location  .loam/tasks/backlog/TASK-001.md -> .loam/tasks/active/TASK-001.md
│
◆  Task TASK-001 updated
    Next    loam task show TASK-001
```

When the file stays in the same folder, as with `--status blocked` while the task is already in `active/`, the output shows the status change without a `location` line.

```bash
loam task update TASK-001 --status blocked
loam task update TASK-001 --feature add:FEAT-002 --feature remove:FEAT-001
loam task update TASK-001 --status completed
```

With `--json`, `task update` returns the updated task detail plus `previous` for the before state and `next` for the suggested follow-up command.

## Related documentation

- [Verify](./verify)
- [Check](./check)
- [Status](./status)
- [Core Concepts](../concepts/core-concepts)
- [Quick Start](../getting-started/quick-start)
