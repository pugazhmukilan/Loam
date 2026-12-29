---
name: implement-feature
description: Plan, implement, verify, and document a feature task with post-change foundation maintenance.
whenToUse: When implementing a planned feature or enhancement that has a task document.
skills:
  - task-planning
  - implementation
  - testing
  - verification
  - documentation-maintenance
  - project-maintenance
inputs:
  - Active feature task with acceptance criteria
  - Relevant foundation context and feature map
outputs:
  - Implemented and verified change
  - Updated task, feature map, and affected documentation
---

# Implement Feature

## Preconditions

1. Confirm a task exists with a clear requirement, acceptance criteria, and verification plan (`loam task show <TASK-ID>`). If not, run the `create-task` workflow first.
2. Read [engineering principles](../instructions/engineering-principles.md), [coding standards](../instructions/coding-standards.md), [architecture rules](../instructions/architecture-rules.md), and [security standards](../instructions/security-standards.md).
3. Read [project overview](../context/project-overview.md), [conventions](../context/conventions.md), the relevant feature map from [feature index](../features/feature-index.md), and related decisions.
4. Load only the code and tests the task needs. Ask the developer about unresolved ambiguity or architectural change before coding.

## Steps

1. Use the `task-planning` and `implementation` skills to refine the execution plan and move the task to active if needed.
2. Implement the smallest coherent change that satisfies the acceptance criteria. Record decisions or deviations in the task's Execution Record.
3. Add or update tests following the `testing` skill. Run targeted checks while iterating.
4. Use the `verification` skill and run `loam verify --task <TASK-ID>` (or the applicable subset). Record truthful evidence in the task.
5. Run the `project-maintenance` skill to review the diff, identify genuinely affected features and documentation, and apply updates using `documentation-maintenance` rules. Ask before destructive or architectural edits.
6. Update the task's Execution Record, Verification Evidence, and Completion & Handoff sections; refresh [active work](../state/active-work.md) and [progress](../state/progress.md) when meaningful.
7. Validate the foundation with `loam check`.

## Completion Checklist

- [ ] Acceptance criteria met and checked against the diff.
- [ ] Tests added or updated for changed behavior.
- [ ] Verification evidence recorded truthfully.
- [ ] Feature map and affected docs updated, or explicitly confirmed unaffected.
- [ ] Foundation validation passes or remaining issues are reported.
- [ ] Task status and active work updated.
