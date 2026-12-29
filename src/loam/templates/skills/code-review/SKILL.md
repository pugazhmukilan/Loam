---
name: code-review
version: "1.0.0"
description: Review changes against acceptance criteria, engineering standards, architecture, security, and tests with prioritized actionable findings.
---

# Code Review

## Purpose

Find real defects, risks, and maintainability problems in a change before it is accepted. Reviews are evidence-based, scoped to the change, and separate blockers from suggestions.

## When to Use

- Before completing a task, merging a branch, or opening a pull request.
- When the developer requests a review of specific files or a diff.
- After a risky refactor or bug fix.

## Inputs and Preconditions

- Diff or list of changed files and the relevant task with acceptance criteria.
- Access to surrounding code, tests, and project standards.
- Existing verification results when available.

## Procedure

1. **Establish scope and intent.** Read the task requirement, acceptance criteria, and changed files. Confirm what the change is supposed to do before judging it.
2. **Read the surrounding code.** Inspect full files and call sites where needed, not only diff hunks. Check consistency with documented [architecture](../../../.loam/context/architecture.md), [conventions](../../../.loam/context/conventions.md), and feature maps.
3. **Evaluate systematically:**
   - Correctness: logic, edge cases, error handling, concurrency, resource cleanup.
   - Acceptance criteria: each criterion addressed and testable.
   - Standards: [coding standards](../../../.loam/instructions/coding-standards.md) and local patterns.
   - Security: input handling, secrets, authorization, unsafe dependencies per [security standards](../../../.loam/instructions/security-standards.md).
   - Architecture: boundaries respected, no unsanctioned structural change.
   - Tests: meaningful coverage for changed behavior, including failure paths.
   - Documentation: affected feature maps, context, and changelog updated when needed.
4. **Classify findings** by severity: `critical` (data loss, security, broken core behavior), `high` (likely defect or missing requirement), `medium` (maintainability or edge-case risk), `low` (minor improvement). Provide file and line references and a concrete fix.
5. **Report limitations.** State what was not reviewed and whether tests were run. Never claim checks passed without observing them.
6. **Summarize clearly.** Lead with blocking findings, then non-blocking suggestions, then questions. Approve only when no blocking issues remain.

## References

- [Engineering principles](../../../.loam/instructions/engineering-principles.md)
- [Coding standards](../../../.loam/instructions/coding-standards.md)
- [Security standards](../../../.loam/instructions/security-standards.md)
- [Architecture rules](../../../.loam/instructions/architecture-rules.md)
- [Verification rules](../../../.loam/instructions/verification-rules.md)
- [Feature index](../../../.loam/features/feature-index.md)

## Completion Criteria

- Findings reference exact files and lines and include impact and remediation.
- Findings are prioritized and separated from open questions.
- Review coverage and verification limitations are stated.
- A clear conclusion is given: blocking issues, non-blocking notes, or no findings.
