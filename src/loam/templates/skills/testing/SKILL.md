---
name: testing
version: "1.0.0"
description: Choose risk-appropriate tests, write them following project patterns, run them, and report truthful results including gaps.
---

# Testing

## Purpose

Provide confidence that changed behavior works and remains working. Tests are chosen by risk, follow existing project conventions, and produce honest evidence.

## When to Use

- Adding or changing behavior that needs automated coverage.
- A bug fix needs regression coverage.
- Planning or executing the verification part of a task.

## Inputs and Preconditions

- Task acceptance criteria and verification plan.
- Existing test framework, helpers, and patterns in the repository.
- Check configuration in `{{ foundation.root }}/verification/checks.yaml`.

## Procedure

1. **Identify behavior and risks.** List what could break: new behavior, edge cases, error paths, integrations, security boundaries, regressions. Read the relevant acceptance criteria.
2. **Inspect existing tests first.** Match the project's framework, layout, naming, fixtures, and assertion style. Do not introduce a new test framework or dependency without approval.
3. **Choose the smallest effective level.** Use unit tests for isolated logic, integration tests for component interaction, and end-to-end tests only where the risk justifies them. See [verification strategy](../../../.loam/verification/strategy.md).
4. **Write deterministic tests.** Avoid real clocks, network calls, random data, and shared mutable state unless the test is explicitly an integration test controlling them. One behavior per test with clear failure messages.
5. **Cover negative paths.** Test invalid input, failure handling, boundary conditions, and regressions related to the change.
6. **Run tests you add or touch.** Execute focused tests during development and the configured suite through `loam verify` when available.
7. **Report honestly.** State exact commands or check IDs, pass/fail counts, failures, skips, and environment limitations. Never report an unrun test as passing.

## References

- [Verification strategy](../../../.loam/verification/strategy.md)
- [Verification rules](../../../.loam/instructions/verification-rules.md)
- [Coding standards](../../../.loam/instructions/coding-standards.md)
- [Verify changes workflow](../../../.loam/workflows/verify-changes.md)

## Completion Criteria

- Tests cover the changed behavior and relevant failure paths.
- Tests match project conventions and are deterministic.
- Executed tests and outcomes are recorded accurately.
- Untested risks or skipped tests are explicitly reported.
