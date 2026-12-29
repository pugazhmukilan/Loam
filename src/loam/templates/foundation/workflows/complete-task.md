---
name: complete-task
description: Confirm criteria and evidence, finalize documentation and state, and close a task safely.
whenToUse: When all implementation work for a task is done and it is ready to move to completed.
skills:
  - verification
  - documentation-maintenance
  - session-management
inputs:
  - Task ID in active or backlog
  - Verification evidence or passing verification report
outputs:
  - Completed task file in the completed directory
  - Updated state and handoff notes
---

# Complete Task

1. Open the task with `loam task show <TASK-ID>` and review every acceptance criterion. Do not mark unmet criteria as done; ask the developer if scope changed.
2. Confirm verification evidence:
   - A completed `Verification Evidence` section with exact checks and outcomes, or
   - A passing verification report referencing the task (`loam verify --task <TASK-ID>`).
   If evidence is missing or failing, run verification or return to implementation.
3. Use the `documentation-maintenance` skill to ensure affected feature maps, context, changelog, and ADRs are current. Update [active work](../state/active-work.md) and [progress](../state/progress.md).
4. Complete the task's Execution Record and Completion & Handoff sections, including follow-ups that remain.
5. Move the task to completed with `loam task update <TASK-ID> --status completed`. If the completion guard refuses, resolve the evidence gap instead of bypassing it; use `--force` only with explicit developer approval and record why.
6. Use the `session-management` skill to refresh [current state](../state/current-state.md) and write a handoff note if work continues later.
7. Run `loam check` and report any remaining issues.

## Completion Checklist

- [ ] Every acceptance criterion verified or explicitly explained.
- [ ] Verification evidence present and truthful.
- [ ] Feature maps, context, changelog, state, and handoff updated as applicable.
- [ ] Task file lives in the completed directory.
- [ ] Remaining follow-ups recorded.
- [ ] Foundation validation reported.
