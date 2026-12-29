# Verification Strategy

## Risk-Based Approach

Verification depth follows risk and blast radius. A typo fix may need only linting and a targeted test; a change to shared infrastructure or public interfaces needs broader regression and integration coverage. Record the risk rationale in the task's Verification Plan.

## Verification Levels

| Level | Purpose | Typical examples |
| --- | --- | --- |
| `static-analysis` | Catch syntax and obvious defects without running behavior | compile checks, schema validation |
| `formatting` | Enforce repository formatting | formatter check mode |
| `linting` | Catch style and likely bugs | linter |
| `type-checking` | Validate static types | type checker |
| `unit-testing` | Verify isolated behavior | unit test suite |
| `integration-testing` | Verify cooperating components | integration tests |
| `runtime-testing` | Exercise real runtime paths | startup or smoke commands |
| `e2e-testing` | Verify complete user flows | end-to-end tests |
| `regression-testing` | Confirm prior behavior remains intact | regression suite |
| `architecture-validation` | Validate boundaries and structure rules | architecture linters |

## Check Selection Rules

- Run checks configured in `checks.yaml`; never assume a check exists because a tool is conventional for the stack.
- Default verification runs all enabled checks in configuration order.
- A task with `checks: [ids]` runs only those checks; the task should list the checks relevant to its risk.
- `loam verify --changed` selects checks whose `appliesTo` globs match changed files, plus baseline checks with no `appliesTo` filter. With no changed files only baseline checks run.
- A disabled or out-of-scope check is reported as `skipped`, never as passed.
- Zero enabled checks is a configuration error, not a pass.

## Evidence Rules

Evidence must state what ran, the outcome, and the report path. Store reports in `{{ foundation.root }}/verification/reports/`; task verification appends a truthful evidence bullet to the task file. Follow [verification rules](../instructions/verification-rules.md) for honesty and completion requirements.

## Handling Failures

A failing check blocks completion unless the developer explicitly accepts the risk. Timeouts are failures. When a check cannot run, record the blocker and leave the task incomplete. Re-run affected checks after fixes and keep prior failed evidence intact.

## Configuration

Checks, defaults, timeouts, and file globs live in [checks.yaml](checks.yaml). Keep commands exact and deterministic; do not put secrets in commands or output.
