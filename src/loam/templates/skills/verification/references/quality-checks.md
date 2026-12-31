# Quality-Check Setup Reference

Use this reference when `{{ foundation.root }}/verification/checks.yaml` has no enabled checks or contains disabled lint/format/type-check candidates. The goal is to configure only checks the developer confirms, using the project's real tooling.

## Decision Flow

1. **Read current configuration and evidence.** Inspect `checks.yaml` candidates, `.loam/context/project-overview.md`, `.loam/context/conventions.md`, manifests, scripts, and tool configuration files such as `ruff.toml`, `eslint.config.*`, `.prettierrc*`, `tsconfig.json`, `mypy.ini`, `pyrightconfig.json`, `.golangci.yml`, `clippy.toml`, `analysis_options.yaml`, or `.rustfmt.toml`.
2. **If disabled candidates exist**, show the concrete proposal to the developer and ask for approval. Example:
   > Detected Ruff. Enable `ruff check .` (linting) and `ruff format --check .` (formatting) as verification checks?
   Include the exact commands and levels. Do not enable them before the answer.
3. **If no candidates exist but the project has stack evidence**, ask whether the developer wants lint, formatting, or type-check checks and which tool the project uses. Do not invent a tool or force a linter.
4. **If the project has no relevant tooling**, ask whether verification is needed. If the developer declines, leave `checks.yaml` unconfigured and do not ask again in the same session.
5. **If the developer declines detected candidates**, leave them commented/disabled (or leave `checks.yaml` empty) and report that verification is not configured. Do not modify lint/format configuration files.
6. **If the developer approves**, enable only the approved checks:
   - Set `enabled: true` and use check-only commands.
   - Keep linting, formatting, and type-checking as separate checks.
   - Set `level` from tool role and conservative `appliesTo` globs for source files.
   - Set `verification.configured: true` in `{{ foundation.root }}/config/project.yaml`.
   - Validate the command exists and launches in the project environment before enabling it.
   - Run `loam verify` (or `loam verify --task <TASK-ID>`) and `loam check`.

## Candidate Ownership

- Commented candidates in `checks.yaml` are canonical LOAM suggestions from detected project signals. They are inactive and `loam verify` does not run them.
- Tool and manifest files created by the developer or project setup (for example `ruff.toml`, `eslint.config.js`, `.prettierrc`, `tsconfig.json`) remain the source of truth for that tool's rules. LOAM reads their presence; it does not edit them.
- Do not maintain a second full command catalog here. Inspect the project and its scripts first. If a package script such as `npm run lint` already exists, prefer it over a raw binary command.

## Common Stack Examples

Use these only as suggestions after confirming the project actually uses the tool and the executable is available:

| Stack | Linting | Formatting | Type checking |
| --- | --- | --- | --- |
| Python / Ruff | `ruff check .` | `ruff format --check .` | `mypy .` or `pyright` |
| Python / Flake8 | `flake8 .` | — | `mypy .` or `pyright` |
| Node / React | `eslint .` or existing lint script | `prettier --check .` or existing format script | `tsc --noEmit` or existing typecheck script |
| Flutter / Dart | `flutter analyze` | `dart format --output=none --set-exit-if-changed .` | — |
| Go | `golangci-lint run` | — | — |
| Rust | `cargo clippy -- -D warnings` | `cargo fmt -- --check` | `cargo check` |

`appliesTo` selects whether the whole check runs for `loam verify --changed`; it does not narrow the command itself. Use source globs such as `**/*.py`, `**/*.ts`, `**/*.tsx`, `**/*.js`, `**/*.dart`, `**/*.go`, or `**/*.rs`. Leave `appliesTo` empty only for baseline checks that should always run.

## Guardrails

- Never configure auto-fix or mutating commands in `checks.yaml`: use `ruff check` (not `--fix`), `ruff format --check` (not plain `ruff format`), `eslint` without `--fix`, `prettier --check` (not `--write`), and `cargo fmt -- --check`.
- Do not install tools, modify lint/format configuration, or enable checks without explicit user approval.
- Do not guess a command when the stack or tool is ambiguous; ask or leave verification unconfigured.
- Do not use `npx`/downloading fallbacks that may fetch packages during `loam verify`. Prefer existing project scripts or locally installed executables.
- If a command launches but fails, record the real result; do not weaken or disable the check to make verification pass.
- If verification remains unconfigured, report that honestly; never claim checks passed.

For scope selection and result interpretation, follow the [verification workflow](verification-workflow.md) and [evidence guide](evidence-guide.md).
