---
name: implementation
version: "1.0.0"
description: Execute an approved task plan with minimal, consistent changes while recording decisions, deviations, and verification progress in the task.
---

# Implementation

## Purpose

Implement an approved task safely: follow repository standards and local patterns, keep changes scoped, preserve behavior outside the task, and keep the task record truthful about what was done.

## When to Use

- A task has a clear plan and acceptance criteria and implementation is starting or continuing.
- After a failed review or verification, when applying fixes to an existing task.

## Inputs and Preconditions

- An active task with requirement, scope, and acceptance criteria.
- Relevant instructions, context, and feature map.
- Read access to the code and tests to be changed.

## Procedure

1. **Load the approved plan.** Read the task document and confirm status is `active` (`loam task update <ID> --status active` if still in backlog). Read [coding standards](../../../.loam/instructions/coding-standards.md), [architecture rules](../../../.loam/instructions/architecture-rules.md), [security standards](../../../.loam/instructions/security-standards.md), and relevant [conventions](../../../.loam/context/conventions.md).
2. **Inspect before editing.** Read the code, tests, and neighboring patterns touched by the plan. If the plan conflicts with reality, update the plan or ask the developer before proceeding.
3. **Implement in small steps.** Make the smallest coherent change that satisfies the plan. Do not perform unrelated cleanup or refactoring. Follow existing naming, error handling, and structure.
4. **Handle unknowns explicitly.** If a decision affects architecture, public behavior, dependencies, or sensitive areas, get developer approval before acting. Record durable decisions as ADRs and link them in the task.
5. **Record progress.** Add dated notes to the task's Execution Record for decisions, deviations, and touched areas. Do not rewrite earlier history.
6. **Check as you go.** Run relevant targeted tests or checks after meaningful changes; report failures instead of suppressing them.
7. **Prepare for verification.** Ensure acceptance criteria are addressed, tests are updated as needed, and the verification plan can be executed. Hand off to the verification skill or workflow.

## References

- [Coding standards](../../../.loam/instructions/coding-standards.md)
- [Architecture rules](../../../.loam/instructions/architecture-rules.md)
- [Security standards](../../../.loam/instructions/security-standards.md)
- [Project conventions](../../../.loam/context/conventions.md)
- [Feature index](../../../.loam/features/feature-index.md)
- [Verification rules](../../../.loam/instructions/verification-rules.md)

## Completion Criteria

- Changes are limited to task scope and match local conventions.
- Decisions and deviations are recorded in the task.
- Relevant tests are added or updated.
- Implementation is ready for verification against every acceptance criterion.
- No unrelated files or generated artifacts were modified.
