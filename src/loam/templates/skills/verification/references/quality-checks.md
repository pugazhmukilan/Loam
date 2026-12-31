# Verification Check Setup Reference

Use this reference when `{{ foundation.root }}/verification/checks.yaml` has no enabled checks, contains disabled candidates, or project evidence suggests checks that are not configured yet. This includes lint, formatting, type-checking, and test checks such as unit, integration, or end-to-end tests.

The developer makes the final decision. LOAM itself does not create lint rules or enable checks; the agent asks, then updates `checks.yaml` only after approval.

## Decision Flow

1. **Inspect configuration and project evidence.** Read `checks.yaml`, `.loam/context/project-overview.md`, `.loam/context/conventions.md`, manifests, scripts, CI configuration, tool configs, and test files or directories. Look for evidence of formatting, linting, type-checking, unit tests, integration tests, e2e tests, runtime smoke checks, regression suites, or architecture validation.
2. **Separate what is known from what is missing.**
   - Disabled candidates in `checks.yaml` are concrete LOAM suggestions from detected signals.
   - A tool or test file exists, but no check is configured: this is a check opportunity.
   - Nothing relevant exists: ask the developer whether checks are needed at all.
3. **Suggest across check kinds, not just lint.** Present the relevant categories and exact commands when known. For example:
   - Detected lint/format/type-check configs: propose those candidates.
   - Found `tests/` or `*.test.*` files but no test check: suggest a `unit-testing` check and ask which runner/command the project uses.
   - Found integration or e2e directories/scripts: suggest those levels separately; do not merge them into one vague "tests" check.
   - If the project is empty or has no tooling, ask whether they want any checks and which kind.
4. **Ask the user one clear question.** Example:
   > I found disabled candidates for Ruff lint and format, plus tests under `tests/` with no test check. Enable the Ruff checks? Which test command should I add, for example `pytest -q`?
   Do not enable or add anything before the answer.
5. **If the developer approves**, enable or add only the approved checks:
   - Update `.loam/verification/checks.yaml` directly; the agent owns this edit with approval. There is no interactive `loam init`/`verify` prompt that adds checks.
   - Use check-only commands and separate checks for different levels.
   - Set `level`, conservative `appliesTo` globs, and `enabled: true`.
   - Validate that the command exists and launches in the project environment.
   - Set `verification.configured: true` in `{{ foundation.root }}/config/project.yaml`.
   - Run `loam verify` (or `loam verify --task <TASK-ID>`) and `loam check`.
6. **If the developer declines or does not know**, leave checks disabled/empty and report that verification is not configured. Do not ask again in the same session.

## Check Kinds and Evidence

Use the detection evidence to decide what to suggest. The exact command must be validated; the examples below are not automatic guesses.

| Level | Evidence to look for | Typical check-only command |
| --- | --- | --- |
| `static-analysis` | Analyzer or build-check config/scripts | Existing script or analyzer check command |
| `formatting` | Formatter config or format-check script | `ruff format --check .`, `prettier --check .`, `cargo fmt -- --check` |
| `linting` | Linter config or lint script | `ruff check .`, `eslint .`, `golangci-lint run`, `flutter analyze` |
| `type-checking` | `tsconfig.json`, mypy/pyright config, typecheck script | `tsc --noEmit`, `mypy .`, `pyright` |
| `unit-testing` | `tests/`, `test_*.py`, `*.test.*`, `__tests__/`, test script/config | `pytest -q`, `npm test`, `flutter test`, `go test ./...`, `cargo test` |
| `integration-testing` | `tests/integration/`, `integration/`, integration script/config | Existing project integration command |
| `runtime-testing` | Documented smoke/startup check or runtime script | Existing project smoke command |
| `e2e-testing` | `e2e/`, Playwright/Cypress config or e2e script | Existing script, `playwright test`, or `cypress run` |
| `regression-testing` | Explicit regression suite or script | Existing project regression command |
| `architecture-validation` | Boundary/import rules, link checker, custom validation script | Existing architecture or validation script |

Test files prove that testing exists, but they may not reveal the runner or exact command. If no test script or runner config is detected, ask which command to use rather than assuming `pytest`, `jest`, or another runner.

## Candidate Ownership

- Commented candidates in `checks.yaml` are canonical LOAM suggestions from detected project signals. They are inactive and `loam verify` does not run them.
- Project tool files created by the developer or project setup (for example `ruff.toml`, `eslint.config.js`, `.prettierrc`, `tsconfig.json`, `pytest.ini`, `vitest.config.ts`) remain the source of truth for that tool's rules.
- LOAM reads those files as detection evidence and never edits them. It does not create lint rules or test configuration.
- The agent edits `checks.yaml` after approval. If the user explicitly asks the agent to create or fix project lint/test configuration as a separate coding task, that is a normal project change, not something LOAM does during `init` or `verify`.
- Prefer existing package scripts such as `npm run lint` or `npm test` when they exist.

## Common Command Examples

Use these only after confirming the project uses the tool and the command is available:

| Stack | Lint | Format | Tests |
| --- | --- | --- | --- |
| Python / Ruff | `ruff check .` | `ruff format --check .` | `pytest -q` or existing test script |
| Python / Flake8 | `flake8 .` | — | `pytest -q` or existing test script |
| Node / React | `eslint .` or lint script | `prettier --check .` or format script | `npm test`, `vitest run`, or `jest` |
| Flutter / Dart | `flutter analyze` | `dart format --output=none --set-exit-if-changed .` | `flutter test` |
| Go | `golangci-lint run` | — | `go test ./...` |
| Rust | `cargo clippy -- -D warnings` | `cargo fmt -- --check` | `cargo test` |

`appliesTo` selects whether the whole check runs for `loam verify --changed`; it does not narrow the command itself. Use source globs for linters/type checkers (for example `**/*.py`, `**/*.ts`, `**/*.dart`) and include source and test globs for test checks when appropriate. Leave `appliesTo` empty only for baseline checks that should always run.

## Guardrails

- Never configure auto-fix or mutating commands in `checks.yaml`: use `ruff check` (not `--fix`), `ruff format --check` (not plain `ruff format`), `eslint` without `--fix`, `prettier --check` (not `--write`), and `cargo fmt -- --check`.
- Do not install tools or edit project lint/format/test configuration without explicit user approval. LOAM never does this during `init` or `verify`.
- Do not guess a check kind or command when evidence is ambiguous; ask the user or leave verification unconfigured.
- Do not use `npx`/downloading fallbacks that may fetch packages during `loam verify`. Prefer existing project scripts or locally installed executables.
- If a command launches but fails, record the real result; do not weaken or disable the check to make verification pass.
- If verification remains unconfigured, report that honestly; never claim checks passed.
- A unit test file is evidence to suggest `unit-testing`, not permission to enable or invent a test command.

For scope selection and result interpretation, follow the [verification workflow](verification-workflow.md) and [evidence guide](evidence-guide.md).
