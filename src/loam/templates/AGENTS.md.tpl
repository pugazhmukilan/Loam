# {{ project.name }} — Agent Guide

LOAM {{ foundation.version }} maintains a centralized project foundation in `{{ foundation.root }}/` for every AI agent working in this repository. This file is the single always-on entry point; details live in the referenced files below.

## Operating Rules

1. **Understand before changing.** Read the relevant foundation documents and existing code before editing.
2. **Never treat assumptions as facts.** Record unknowns as pending investigation instead of inventing explanations.
3. **Ask when ambiguous.** Clarify scope, requirements, and risky assumptions before implementation.
4. **Plan non-trivial work.** Create or update a task, define acceptance criteria, and create a task for every change beyond a trivial fix.
5. **Keep changes minimal and consistent.** Follow existing project patterns and avoid unrelated rewrites.
6. **Never claim verification that did not happen.** Report exactly what ran, what passed, what failed, and what was skipped.
7. **Update affected knowledge.** Refresh context, feature maps, state, and documentation when behavior or structure changes.
8. **Ask before destructive or architectural changes.** Get explicit approval for data loss, public interface breaks, new dependencies, or architecture shifts.
9. **Prefer targeted context reads.** Load only the foundation files relevant to the current activity.

## Reading Guide

| Activity | Required reading | Skill | Workflow |
| --- | --- | --- | --- |
| Start a session | `{{ foundation.root }}/state/current-state.md`, `active-work.md`, latest handoff | `session-management` | `start-session` |
| Create a task | `{{ foundation.root }}/instructions/engineering-principles.md` | `task-planning` | `create-task` |
| Implement a feature | `{{ foundation.root }}/context/project-overview.md`, relevant feature map, instructions | `implementation` | `implement-feature` |
| Fix a bug | `{{ foundation.root }}/context/architecture.md`, `{{ foundation.root }}/instructions/verification-rules.md` | `debugging` | `fix-bug` |
| Review code | Task acceptance criteria and changed files | `code-review` | `review-code` |
| Verify changes | `{{ foundation.root }}/verification/strategy.md`, `checks.yaml` | `verification` | `verify-changes` |
| Update documentation | `{{ foundation.root }}/instructions/documentation-rules.md` | `documentation-maintenance` | `update-documentation` |
| Maintain after changes | `{{ foundation.root }}/state/current-state.md` | `project-maintenance` | `implement-feature` or `fix-bug` |
| Complete a task | Task acceptance criteria and verification evidence | `verification`, `session-management` | `complete-task` |
| Hand off a session | `{{ foundation.root }}/state/progress.md` | `session-management` | `session-handoff` |

## Foundation Map

- `{{ foundation.root }}/instructions/` — engineering, coding, security, architecture, documentation, and verification standards.
- `{{ foundation.root }}/context/` — project overview, architecture, conventions, constraints, glossary, and decision records.
- `{{ foundation.root }}/state/` — current state, active work, progress log, and session handoffs.
- `{{ foundation.root }}/tasks/` — backlog, active, completed tasks, and task templates.
- `{{ foundation.root }}/features/` — feature index and feature maps.
- `{{ foundation.root }}/workflows/` — repeatable procedures for common activities.
- `{{ foundation.root }}/verification/` — verification strategy, checks configuration, and reports.
- `{{ foundation.root }}/documentation/` — documentation index, changelog, and maintenance log.
- `{{ foundation.root }}/tools/` — project-local deterministic tools and references.
- `{{ foundation.root }}/config/` — machine-readable foundation and project configuration.
- `.agents/skills/` — skills shared by Codex, Copilot, and OpenCode.
- `.claude/skills/` — mirrored skills for Claude Code.
- `{{ foundation.root }}/reports/` — initialization, validation, and maintenance reports.

## Task Lifecycle

- Statuses: `backlog`, `active`, `blocked`, `completed`.
- Files live in `{{ foundation.root }}/tasks/backlog/`, `active/` (including blocked tasks), and `completed/`.
- Use `loam task create`, `loam task list`, `loam task show <id>`, and `loam task update <id>`.
- Completion requires verification evidence: a non-empty Verification Evidence section or a passing verification report for the task.

## Verification

Configured checks live in `{{ foundation.root }}/verification/checks.yaml`. Run `loam verify`, `loam verify --task <id>`, or `loam verify --changed`. Reports are written to `{{ foundation.root }}/verification/reports/`. Report failed and skipped checks honestly; never describe an unrun check as passing.

## Maintenance

After code changes, use the `project-maintenance` skill to review git changes, identify genuinely affected features and documentation, and update only what needs updating. Ask for approval before destructive or architectural edits. Validate the foundation with `loam check`.

## Critical Constraints

- Never commit or write secrets, credentials, or private keys into code, documentation, reports, or task files.
- Never modify files outside the requested scope without explicit approval.
- Never bypass verification, tests, or completion requirements.
- Never edit generated foundation state or skill copies by hand when a LOAM command owns them; use `loam sync` for skill mirroring.
- Preserve existing user content in entry files; only LOAM managed blocks are managed by the CLI.
