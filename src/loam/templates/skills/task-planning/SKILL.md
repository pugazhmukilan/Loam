---
name: task-planning
version: "1.0.0"
description: Clarify requirements, define scope, analyze dependencies, and write an actionable LOAM task with acceptance criteria and a verification plan.
---

# Task Planning

## Purpose

Convert a request into a scoped, verifiable task before implementation. Planning clarifies the requirement, separates included and excluded work, exposes risks and dependencies, and produces objective acceptance criteria.

## When to Use

- The developer asks for new work or a change that is not yet captured as a task.
- An existing task has ambiguous requirements, missing acceptance criteria, or unresolved assumptions.
- Before starting implementation of a task whose plan has not been reviewed.

## Inputs and Preconditions

- The developer's request and any relevant issue or reproduction details.
- Relevant context documents, feature maps, and instructions.
- Access to `loam task create` and `loam task update`.

## Procedure

1. **Analyze the requirement.** State the problem, who is affected, and the observable outcome. Separate stated facts from assumptions. Read [engineering principles](../../../.loam/instructions/engineering-principles.md) and relevant context.
2. **Ask clarifying questions.** Resolve ambiguity about behavior, scope boundaries, compatibility, data, and verification. Batch questions and propose safe defaults for developer approval. Never silently assume high-impact requirements.
3. **Define scope.** List work included and explicitly excluded. Identify affected components, features, and documentation.
4. **Analyze dependencies and risks.** Identify prerequisite tasks, external systems, architectural decisions, and risky changes that need approval.
5. **Draft the implementation plan.** Describe ordered steps, files or modules likely affected, tests, and rollback considerations. Keep the plan at the level needed to guide work without over-specifying unknown details.
6. **Write acceptance criteria.** Each criterion must be objectively checkable. Avoid vague phrases such as "works well".
7. **Write the verification plan.** Name checks to run (specific check IDs or `loam verify --task <ID>`), tests to add, and manual validation needed. See [verification rules](../../../.loam/instructions/verification-rules.md).
8. **Create or update the task.** Use `loam task create --title "<title>" --priority <p>` (add `--feature <ID>` when known, `--light` only for trivial changes). Fill the created document, replacing template comments with real content. Record clarifications and approved assumptions in the task.
9. **Confirm readiness.** Present the task summary and ask the developer to confirm before starting when the task is non-trivial.

## References

- [Engineering principles](../../../.loam/instructions/engineering-principles.md)
- [Verification rules](../../../.loam/instructions/verification-rules.md)
- [Default task template](../../../.loam/tasks/templates/task-default.md)
- [Light task template](../../../.loam/tasks/templates/task-light.md)
- [Feature index](../../../.loam/features/feature-index.md)

## Completion Criteria

- Requirement, expected outcome, scope included/excluded, and dependencies are documented.
- Clarifying questions are answered or recorded as approved assumptions.
- Acceptance criteria are objective and individually verifiable.
- Verification plan names concrete checks or evidence.
- Task exists in LOAM with no unresolved template placeholders.
