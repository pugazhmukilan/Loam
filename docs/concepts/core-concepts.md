---
title: Core Concepts
description: Tasks, features, agents, checks, and the rules LOAM uses to keep them consistent.
---

# Core Concepts

These are the objects LOAM keeps in the repository. They are files, not rows in a service.

## Tasks

A task is a Markdown file under `.loam/tasks/` with YAML frontmatter. `loam task` creates, lists, shows, and updates tasks. Move tasks with `loam task update` so the folder and the frontmatter stay together.

| Status | Folder | Meaning |
| --- | --- | --- |
| `backlog` | `.loam/tasks/backlog/` | Not started. |
| `active` | `.loam/tasks/active/` | Work in progress. |
| `blocked` | `.loam/tasks/active/` | Waiting. The status is `blocked`; the folder stays `active`. |
| `completed` | `.loam/tasks/completed/` | Finished, with verification evidence unless `--force` was used. |

Priorities are `low`, `medium`, `high`, and `critical`. The default priority is `medium`. The default id prefix is `TASK` with a width of 3, so the first id is `TASK-001`. Ids are not reused.

The default template includes requirement, outcome, scope, context, acceptance criteria, verification plan, and evidence sections. `--light` uses a shorter template. Acceptance criteria and verification evidence are the sections that define done. Pass `--acceptance-criteria` to `loam task create` to seed the `Acceptance Criteria` section at creation time; plain lines become `- [ ]` checklist items.

## Features

Feature maps live under `.loam/features/`. Ids use the `FEAT` prefix by default, for example `FEAT-001`. Tasks can link to one or more features. `loam task create --feature` warns when an ID is missing from the feature index, while `loam task update --feature` records the link in task frontmatter only. Neither command edits `feature-index.md`; run `loam check` to validate feature links.

Feature statuses used by the foundation are `draft`, `current`, `needs-update`, and `deprecated`.

## Agents and skill roots

`loam init --agents` accepts `claude`, `codex`, `copilot`, `opencode`, or `all`. Fresh and resume runs default to all four; during reconcile, omitting the flag preserves the current agents and passing it adds agents.

| Agent | Entry file | Skill root |
| --- | --- | --- |
| Claude | `AGENTS.md` and a managed block in `CLAUDE.md` | `.claude/skills/` |
| Codex | `AGENTS.md` | `.agents/skills/` |
| GitHub Copilot | `AGENTS.md` and a managed block in `.github/copilot-instructions.md` | `.agents/skills/` |
| OpenCode | `AGENTS.md` | `.agents/skills/` |

When both Claude and another agent are enabled, LOAM keeps both skill roots. `loam sync` copies non-conflicting skill changes in either direction and records content hashes so it can tell which side changed.

## Verification

Checks are declared in `.loam/verification/checks.yaml`. `loam verify` runs the selected checks, captures the command, exit code, duration, and output, and writes a report under `.loam/verification/reports/`. With `--task`, it also appends an evidence entry to the task file.

Result statuses are `passed`, `failed`, `error`, `timeout`, and `skipped`. A check that does not apply to the selection is recorded as `skipped`; the Markdown report table labels it `Not Required`.

## Read-only versus writing commands

`loam status` does not modify project files. `loam check` does not modify foundation content; it writes a validation report. `loam verify` writes reports and, with `--task`, task evidence. `loam init`, `loam task`, and `loam sync` write the files described in their command pages.

## Related documentation

- [Task](../cli/task)
- [Verify](../cli/verify)
- [Sync](../cli/sync)
- [Verification](../guides/verification)
