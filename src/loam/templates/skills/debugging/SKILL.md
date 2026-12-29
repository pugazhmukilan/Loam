---
name: debugging
version: "1.0.0"
description: Reproduce, isolate, and root-cause defects, apply minimal fixes, add regression coverage, and record evidence truthfully.
---

# Debugging

## Purpose

Diagnose incorrect behavior systematically rather than guessing. Confirm reproduction, find the root cause, fix only the cause, and prevent recurrence with regression coverage.

## When to Use

- A test, check, runtime behavior, or user report indicates a defect.
- An intermittent failure needs structured isolation.
- A fix attempt failed and the cause remains unclear.

## Inputs and Preconditions

- Reproduction steps, error output, or failing check result.
- Relevant task or issue record.
- Access to logs, code, and test tooling.

## Procedure

1. **Capture the failure.** Record exact observed behavior, expected behavior, reproduction steps, environment, and full error output. If you cannot reproduce it, say so and gather more evidence rather than guessing.
2. **Read context.** Review the relevant code, recent changes, [architecture](../../../.loam/context/architecture.md), and task notes. Check whether a documented decision or known constraint explains the behavior.
3. **Isolate the cause.** Reduce the reproduction. Form one hypothesis at a time and test it with a targeted observation, log, or test. Distinguish contributing factors from the root cause.
4. **State the root cause.** Explain what is wrong and why, with file references. If the cause is uncertain, continue investigation or report the uncertainty.
5. **Choose the minimal fix.** Prefer fixing the cause over masking symptoms. Consider boundary conditions, security implications, and compatibility. Ask before risky or architectural changes.
6. **Add regression coverage.** Create a test that fails before the fix when practical and passes after it, following existing test patterns.
7. **Verify.** Run the focused test and relevant checks. Record the actual results, including any failures or skipped checks.
8. **Record evidence.** Append root cause, fix, regression test, and verification results to the task's Execution Record and Verification Evidence. Follow [verification rules](../../../.loam/instructions/verification-rules.md).

## References

- [Engineering principles](../../../.loam/instructions/engineering-principles.md)
- [Coding standards](../../../.loam/instructions/coding-standards.md)
- [Verification rules](../../../.loam/instructions/verification-rules.md)
- [Verification strategy](../../../.loam/verification/strategy.md)

## Completion Criteria

- Failure reproduction and root cause are documented, or the inability to reproduce is reported honestly.
- Fix addresses the root cause and stays within scope.
- Regression test exists or its absence is justified.
- Verification evidence recorded truthfully.
