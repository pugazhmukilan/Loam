---
name: create-task
description: Turn a requirement into a clear, scoped, verifiable LOAM task document.
whenToUse: When new work needs to be planned, clarified, and recorded before implementation.
skills:
  - task-planning
inputs:
  - Requirement or problem statement from the developer
outputs:
  - Created task ID and file in the backlog or active directory
---

# Create Task

1. Gather the requirement from the developer. If key details are missing, ask focused questions before writing the task.
2. Follow the `task-planning` skill: restate the requirement, identify scope in and out, dependencies, risks, implementation plan, acceptance criteria, and verification plan.
3. Read [engineering principles](../instructions/engineering-principles.md) and any relevant context or feature map. Do not invent project facts.
4. Create the task with `loam task create --title "<title>" --priority <priority>` (add `--acceptance-criteria "<criterion>"` once per criterion to seed the definition of done when it is already known, `--light` only for genuinely small changes, `--feature <ID>` for known features, and `--status active` if work starts immediately).
5. Open the created file and replace any remaining template placeholders with the clarified requirement, scope, acceptance criteria, verification plan, and documentation impact. Record approved assumptions explicitly.
6. If the work is starting now, move the task to active using `loam task update <TASK-ID> --status active` and update [active work](../state/active-work.md).

## Completion Checklist

- [ ] Requirement and expected outcome are explicit.
- [ ] Scope includes what is excluded.
- [ ] Acceptance criteria are objectively checkable.
- [ ] Verification plan names checks or evidence needed.
- [ ] Dependencies and approved assumptions recorded.
- [ ] Task file saved with no leftover placeholder text.
