---
name: verification
version: "1.0.0"
description: Select applicable project checks, suggest missing lint/format/type-check/test checks to the user when needed, run loam verify, interpret results honestly, and record complete evidence for tasks and changes.
---

# Verification

## Purpose

Ensure changes are verified against configured project checks and that evidence is accurate, traceable, and sufficient for completion. Verification never overstates what ran.

## When to Use

- After implementation or bug fixes, before completing a task.
- When asked whether changes pass project checks.
- When checks fail, time out, or are skipped and evidence must be interpreted.

## Inputs and Preconditions

- Task ID and acceptance criteria, or a description of changed files.
- Configured checks in `{{ foundation.root }}/verification/checks.yaml`.
- Repository state suitable for the selected scope.

## Procedure

1. **Read the rules and configuration.** Review [verification rules](../../../.loam/instructions/verification-rules.md), [strategy](../../../.loam/verification/strategy.md), and [checks.yaml](../../../.loam/verification/checks.yaml). If checks are empty, disabled, present only as commented candidates, or project evidence suggests unconfigured checks such as tests, use [check setup](references/quality-checks.md) to suggest the relevant check kinds and ask the user before adding or enabling anything. Validate approved commands, set `verification.configured: true`, and run verification. If verification stays unconfigured, report that honestly; do not claim success.
2. **Choose scope.** Follow [verification workflow](references/verification-workflow.md):
   - Task-specific: `loam verify --task <TASK-ID>` when the task lists `checks`.
   - Changed files: `loam verify --changed` (optionally `--base <git-ref>`) for diff-scoped work.
   - Full: `loam verify` for broad or integration-level changes.
3. **Run verification.** Execute the command, capture exit code, report path, and summary. Do not modify check definitions to force a pass.
4. **Interpret results.** Distinguish passed, failed, error, timeout, and skipped. Failures and timeouts block completion; skipped checks are not passes. Read failure output excerpts for the cause.
5. **Record evidence.** Append exact evidence using [the evidence guide](references/evidence-guide.md) and the [verification report template](templates/verification-report.md). For task verification, confirm the report link and bullet were added to the task's Verification Evidence section.
6. **Handle failures.** Report the failing check and output to the developer, fix causes when in scope, re-run affected checks, and keep the failed evidence history intact.
7. **State limitations.** Mention checks that could not run, environment constraints, and remaining unverified behavior.

## References

- [Verification workflow](references/verification-workflow.md)
- [Check setup](references/quality-checks.md)
- [Evidence guide](references/evidence-guide.md)
- [Verification report template](templates/verification-report.md)
- [Verification rules](../../../.loam/instructions/verification-rules.md)
- [Verification strategy](../../../.loam/verification/strategy.md)
- [Verify changes workflow](../../../.loam/workflows/verify-changes.md)

## Completion Criteria

- Applicable checks were selected and run (or the inability to run is documented).
- Missing quality checks were enabled only after user approval; unconfigured verification is reported honestly.
- Results include pass, fail, error, timeout, skipped, and report path.
- Task evidence is recorded truthfully and linked to the report.
- No failed or skipped check is represented as passing.
