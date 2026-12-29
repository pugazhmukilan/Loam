---
name: session-management
version: "1.0.0"
description: Load focused context at session start and write accurate state, progress, and handoff records at session end.
---

# Session Management

## Purpose

Make sessions continuous and safe: start by reading only the state and task context needed, and end by recording factual state, progress, and a handoff for the next session.

## When to Use

- Starting a work session in a LOAM-managed project.
- Ending a session with unfinished work, blockers, or decisions the next session needs.
- After a significant task transition that changes the current focus.

## Inputs and Preconditions

- Access to `loam status`, `loam task list`, and `loam task show`.
- Current [state documents](../../../.loam/state/current-state.md) and the latest handoff in `{{ foundation.root }}/state/handoffs/`.
- The active or selected task.

## Procedure

### Session Start

1. Run `loam status` and note foundation health, discovery status, task counts, and attention items.
2. Read [current state](../../../.loam/state/current-state.md), [active work](../../../.loam/state/active-work.md), and the newest handoff file (ignore `_template.md`).
3. Identify the task to work on with `loam task list` and `loam task show <ID>`. If no task is active and the developer has not specified one, ask.
4. Load only relevant instruction, context, and feature map files for that task. Avoid dumping the whole foundation.

### Session End

1. Follow [the handoff protocol](references/handoff-protocol.md). Base the summary on actual diffs, task records, and verification results.
2. Update [current state](../../../.loam/state/current-state.md) frontmatter and body, and refresh [active work](../../../.loam/state/active-work.md).
3. Append meaningful progress to [progress](../../../.loam/state/progress.md).
4. Create a dated handoff file in `{{ foundation.root }}/state/handoffs/` using the template there. State what finished, what remains, blockers, verification status, and concrete next steps.
5. Leave tasks in their truthful status; never mark work complete without evidence. Run `loam check` if state or documentation changed.

## References

- [Handoff protocol](references/handoff-protocol.md)
- [Current state](../../../.loam/state/current-state.md)
- [Active work](../../../.loam/state/active-work.md)
- [Progress log](../../../.loam/state/progress.md)
- [Handoff template](../../../.loam/state/handoffs/_template.md)
- [Start session workflow](../../../.loam/workflows/start-session.md)
- [Complete task workflow](../../../.loam/workflows/complete-task.md)

## Completion Criteria

- Session focus and next action are explicit.
- State files reflect actual work and blockers.
- Handoff record is factual, dated, and actionable.
- Progress log contains only meaningful, dated entries.
- No task status overstates completion.
