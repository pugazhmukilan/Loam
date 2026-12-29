---
name: refactoring
version: "1.0.0"
description: Restructure code while preserving behavior using a safety net, incremental steps, and verification after each meaningful change.
---

# Refactoring

## Purpose

Improve internal structure without changing external behavior. Refactoring is planned, incremental, protected by tests, and never mixed with unrelated feature work.

## When to Use

- Code is difficult to understand or change and a task explicitly includes restructuring.
- A planned implementation requires preparatory behavior-preserving cleanup.
- Duplication or boundary violations need correction within an approved task.

## Inputs and Preconditions

- A task describing the refactoring goal, scope, and non-goals.
- Existing tests or a plan to add characterization tests first.
- Relevant architecture and conventions documentation.

## Procedure

1. **Define behavior to preserve.** State observable behavior, interfaces, and constraints. Confirm with the developer when behavior preservation is ambiguous.
2. **Establish a safety net.** Run existing relevant tests and record the baseline. If coverage is inadequate, add characterization tests before changing structure.
3. **Plan small steps.** Split the refactor into behavior-preserving steps that can be verified independently. Avoid big-bang rewrites and unrelated cleanup.
4. **Apply one step at a time.** Keep edits minimal, follow [coding standards](../../../.loam/instructions/coding-standards.md), and respect [architecture rules](../../../.loam/instructions/architecture-rules.md). Do not change public behavior unless the task explicitly requires it.
5. **Verify each step.** Re-run relevant tests and checks frequently. If behavior changes unexpectedly, stop and investigate.
6. **Record architectural decisions.** If the refactor changes module boundaries or other durable structure, propose an ADR and get approval.
7. **Final verification and documentation.** Run the verification plan, update affected feature maps and architecture context, and record evidence per [verification rules](../../../.loam/instructions/verification-rules.md).

## References

- [Coding standards](../../../.loam/instructions/coding-standards.md)
- [Architecture rules](../../../.loam/instructions/architecture-rules.md)
- [Verification rules](../../../.loam/instructions/verification-rules.md)
- [Feature index](../../../.loam/features/feature-index.md)
- [Feature map template](../../../.loam/features/maps/_template.md)

## Completion Criteria

- Behavior is unchanged unless the task explicitly changes it.
- Refactoring was performed in small verified steps.
- Safety-net tests exist and pass.
- Affected architecture and feature documentation is updated.
- Verification evidence is recorded.
