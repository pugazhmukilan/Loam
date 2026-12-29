# Verification Rules

## Risk-Based Verification

Choose checks based on risk and blast radius. Typical levels are defined in [verification strategy](../verification/strategy.md): static analysis, formatting, linting, type checking, unit, integration, runtime, end-to-end, regression, and architecture validation.

## Evidence Requirements

Every claim of completion needs evidence that states:

- What was run (exact command or check id).
- Whether it passed, failed, timed out, or was skipped, and why.
- Relevant output excerpts or the verification report path.
- What was not verified and why.

## Honesty Rules

Never describe a skipped, unrun, or failed check as passing. Never weaken checks to hide a failure. If verification cannot run, record the blocker and leave the task incomplete unless the developer explicitly accepts the risk.

## Using `loam verify`

Configure checks in `{{ foundation.root }}/verification/checks.yaml`. Run `loam verify` for all enabled checks, `loam verify --changed` for checks matching changed files, or `loam verify --task <TASK-ID>` to attach evidence to a task. Reports are stored under `{{ foundation.root }}/verification/reports/`.

## Completion Gate

A task can move to `completed` only with verification evidence: a non-empty Verification Evidence section or a passing verification report referencing the task. Follow [project conventions](../context/conventions.md) for project-specific verification expectations.
