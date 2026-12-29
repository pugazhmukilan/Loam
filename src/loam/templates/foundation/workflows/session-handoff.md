---
name: session-handoff
description: Summarize session work and leave accurate state, progress, and handoff records for the next session.
whenToUse: Before ending a session with unfinished work, blockers, or context the next session needs.
skills:
  - session-management
inputs:
  - Session activities, decisions, and current verification status
outputs:
  - Updated current state, active work, and progress log
  - Dated handoff record
---

# Session Handoff

1. Review what actually changed in this session: `git status`, task files touched, and verification results. Do not rely on memory alone.
2. Update [current state](../state/current-state.md) frontmatter (`phase`, `focus`, `blockers`, `nextAction`, `updated`) and its body to match reality.
3. Update [active work](../state/active-work.md) with active and blocked task IDs and concrete next steps.
4. Append a dated summary to [progress](../state/progress.md) for meaningful progress.
5. Create a dated handoff file in `{{ foundation.root }}/state/handoffs/` from the handoffs `_template.md`, following the `session-management` skill. Include completed work, in-progress work, blockers, verification status, and recommended next steps.
6. Update affected task records with the current execution notes. Leave unfinished tasks active; never mark them completed without evidence.
7. Run `loam check` if foundation files changed and resolve any errors introduced by the handoff.

## Completion Checklist

- [ ] Current state reflects actual focus, blockers, and next action.
- [ ] Active work table accurate.
- [ ] Progress log appended for meaningful work.
- [ ] Handoff record is factual, dated, and concise.
- [ ] Task records updated without altering history.
- [ ] Foundation validation reported.
