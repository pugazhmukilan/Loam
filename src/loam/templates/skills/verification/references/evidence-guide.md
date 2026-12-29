# Verification Evidence Guide

Evidence must let another person understand exactly what ran and what happened without rerunning everything.

## Required Elements

1. Timestamp or date of execution.
2. Exact command or check selection scope.
3. Report path relative to the project or task.
4. Overall result and counts: executed, passed, failed, skipped.
5. For failures: check id, exit code or timeout, and a short output excerpt.
6. What was not verified and why.

## Example Task Evidence Bullet

The generated bullet has this form (shown without a live link because the report depends on the run):

```text
- 2026-01-15T10:30:00Z: Verification passed (executed 4, passed 4, failed 0, skipped 1). Report: [verify-20260115-103000Z.md](../../../verification/reports/verify-20260115-103000Z.md)
```

When `loam verify --task TASK-NNN` is used, the CLI appends an equivalent bullet with a real relative link to the report and refreshes the task's `updated` field. Do not hand-edit a generated bullet to change its result; rerun verification instead.

## Honesty Rules

- Failed verification is still recorded. Never delete failure evidence.
- `skipped` is not success. Explain why each skipped check was skipped.
- If a check errored before execution (for example a missing tool), say so.
- Mention unverified behavior explicitly in handoffs and completion notes.

## Where Evidence Lives

- Verification reports: `{{ foundation.root }}/verification/reports/verify-*.md`
- Task evidence: `## Verification Evidence` in the task document
- State summaries: [current state](../../../../.loam/state/current-state.md) and session handoffs
- Rules: [verification rules](../../../../.loam/instructions/verification-rules.md)
