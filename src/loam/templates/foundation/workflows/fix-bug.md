---
name: fix-bug
description: Reproduce, diagnose, fix, and verify a defect with regression coverage and maintenance.
whenToUse: When investigating or correcting incorrect behavior in the project.
skills:
  - task-planning
  - debugging
  - testing
  - verification
  - project-maintenance
inputs:
  - Reproduction steps, failing behavior, or error report
outputs:
  - Root cause explanation
  - Minimal fix with regression test
  - Verification evidence and updated task
---

# Fix Bug

1. Capture the observed behavior, expected behavior, and reproduction steps. If the report is incomplete, ask for the missing details.
2. Read [engineering principles](../instructions/engineering-principles.md), [verification rules](../instructions/verification-rules.md), and relevant architecture or feature documentation.
3. Create a task with the `task-planning` skill unless the defect is already tracked. Include reproduction and regression expectations in the task document.
4. Follow the `debugging` skill: reproduce deterministically, isolate the cause, and state the root cause before changing code. Record findings in the task's Execution Record.
5. Apply the minimal fix that addresses the root cause and follows [coding standards](../instructions/coding-standards.md). Avoid unrelated cleanup.
6. Add a regression test using the `testing` skill and run the relevant checks.
7. Use the `verification` skill and run `loam verify --task <TASK-ID>` (or the relevant checks). Record the evidence honestly.
8. Run the `project-maintenance` skill to identify and update genuinely affected feature maps, context, or documentation.
9. Update the task and validate the foundation with `loam check`.

## Completion Checklist

- [ ] Reproduction confirmed before the fix.
- [ ] Root cause documented.
- [ ] Minimal fix applied without unrelated changes.
- [ ] Regression test fails before and passes after the fix when feasible.
- [ ] Verification evidence recorded.
- [ ] Affected documentation and feature maps updated.
- [ ] Foundation validation reported.
