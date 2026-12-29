---
name: start-session
description: Load the minimum project and foundation context needed to begin a work session safely.
whenToUse: At the beginning of every new agent session in a LOAM-managed project.
skills:
  - session-management
  - project-discovery
inputs:
  - Access to the project repository
outputs:
  - Session context summary
  - Selected task or explicit statement that no task is active
---

# Start Session

1. Run `loam status` and inspect foundation health, discovery status, task counts, and attention items.
2. Read [current state](../state/current-state.md), [active work](../state/active-work.md), and the newest handoff file in `{{ foundation.root }}/state/handoffs/` (ignoring `_template.md`).
3. Identify the task for this session with `loam task list` and `loam task show <TASK-ID>`. If no task fits, ask the developer before creating or selecting work.
4. Use the `session-management` skill to summarize the current focus, blockers, and next action. Use `project-discovery` only when project context is missing or stale.
5. Read only the context and instruction files relevant to the selected task: [instructions](../instructions/engineering-principles.md), [context](../context/project-overview.md), [feature index](../features/feature-index.md), and [verification strategy](../verification/strategy.md) as needed.
6. Confirm with the developer what will be worked on before making changes.

## Completion Checklist

- [ ] `loam status` reviewed, including attention items.
- [ ] Current state, active work, and latest handoff read.
- [ ] One task selected, or the developer confirmed no task is active.
- [ ] Only relevant foundation context loaded.
- [ ] Session objective stated before editing starts.
