# Feature Plan: Verification Quality-Check Candidates

**Status:** Proposed  
**Scope:** Deterministic lint/format/type-check candidates for `loam init`, plus user-approved configuration through the verification skill.

## 1. Problem

New LOAM foundations start with an empty `.loam/verification/checks.yaml`. Agents do not know which lint, formatting, or type-check commands are appropriate for the project, and users may not know what to add. This leaves `loam verify` unable to enforce code quality even when the project already has tools such as Ruff, ESLint, Prettier, TypeScript, mypy, or similar configuration.

LOAM cannot simply guess or force a stack-specific tool:

- An empty project has no detectable tooling.
- Existing projects may use different tools, package managers, scripts, and conventions.
- Adding or enabling checks without user confirmation can break existing projects.
- `loam init` is deterministic and must not invoke an agent, install packages, or make project policy decisions.

## 2. Solution

Split the feature into two layers:

1. **Deterministic discovery in `init`**: detect existing tooling and write commented, disabled check candidates into `.loam/verification/checks.yaml`.
2. **Agent-assisted setup in the verification skill**: read the detected candidates and project signals, ask the user whether to enable or add quality checks, validate the command, and enable checks only after approval.

The user makes the final decision. The CLI never prompts for this.

## 3. Flow

### 3.1 Empty or unstructured project

1. User runs `loam init`.
2. Discovery finds no relevant tooling or scripts.
3. `checks.yaml` keeps `checks: []` and contains no lint/format candidates.
4. Later, when verification is needed, the verification skill sees that checks are not configured and asks the user whether they want lint/format checks for the current stack.
5. If the user declines, no checks are added.

### 3.2 Existing project with tooling

1. User runs `loam init` after setting up a Python, Node/React, Flutter, Go, Rust, or other project.
2. Discovery records ecosystems and tooling signals.
3. `init` writes commented, disabled candidates to `checks.yaml` with:
   - unique candidate `id`
   - human-readable `name`
   - verification `level`
   - exact suggested `command`
   - suggested `appliesTo` globs
   - `enabled: false`
4. `init` records detection facts in project overview and conventions as it already does.
5. An agent using the verification skill reads the candidates, asks one clear approval question, validates the command, then uncomments and enables the approved checks.
6. `loam verify` runs only the enabled checks.

### 3.3 Existing project with no lint/format config

1. Discovery detects the ecosystem but no quality-tool config or script.
2. No tool candidate is written because no exact command is known.
3. The verification skill asks whether the user wants lint/format checks and which tool should be used.
4. If approved, the agent adds/enables validated check-only commands and updates project documentation as needed.
5. If declined, leave verification unconfigured.

## 4. Candidate model and mapping

### 4.1 Data shape

Add a small deterministic candidate model, for example:

```python
class CheckCandidate:
    id: str
    name: str
    level: str          # linting, formatting, type-checking, static-analysis
    command: str
    applies_to: list[str]
    source: str         # evidence path or manifest/script source
```

Keep this internal to the init/discovery boundary unless a future command needs to expose it in JSON. It is not an enabled check and must not change `checks.yaml` schema.

### 4.2 Level rules

Level is determined by tool role, not by parsing arbitrary config:

| Signal role | Level |
| --- | --- |
| Linter | `linting` |
| Formatter | `formatting` |
| Type checker | `type-checking` |
| Generic static analyzer | `static-analysis` |

### 4.3 `appliesTo` rules

Use static ecosystem-to-glob defaults:

| Ecosystem | Suggested `appliesTo` |
| --- | --- |
| Python | `**/*.py` |
| JavaScript / TypeScript | `**/*.js`, `**/*.jsx`, `**/*.ts`, `**/*.tsx`, `**/*.mjs`, `**/*.cjs` |
| Dart / Flutter | `**/*.dart` |
| Go | `**/*.go` |
| Rust | `**/*.rs` |

Keep globs broad and conservative. `appliesTo` only controls when a check is selected for `--changed`; it does not narrow the command itself.

### 4.4 Initial supported tool mappings

Start with deterministic mappings for signals already present in discovery. Prefer existing package scripts first. Add exact commands only when the tool signal is known.

| Detected signal | Candidate role | Suggested command |
| --- | --- | --- |
| Package script such as `lint`, `format:check`, `typecheck` | Existing behavior | Existing detected script command |
| `ruff.toml` / `.ruff.toml` | `lint-python` | `ruff check .` |
| `ruff.toml` / `.ruff.toml` | `format-python` | `ruff format --check .` |
| `.flake8` | `lint-python` | `flake8 .` |
| `.pylintrc` | `lint-python` | `pylint .` |
| `mypy.ini` / `.mypy.ini` | `typecheck-python` | `mypy .` |
| `pyrightconfig.json` | `typecheck-python` | `pyright` |
| ESLint config markers | `lint-node` | `eslint .` |
| Prettier config markers | `format-node` | `prettier --check .` |
| `tsconfig.json` | `typecheck-ts` | `tsc --noEmit` |
| `.golangci.yml` | `lint-go` | `golangci-lint run` |
| `clippy.toml` | `lint-rust` | `cargo clippy -- -D warnings` |
| `analysis_options.yaml` | `lint-dart` | `flutter analyze` |
| `.rustfmt.toml` | `format-rust` | `cargo fmt -- --check` |

If a marker is ambiguous, unsupported, or disconnected from a reliable command, omit the candidate rather than guessing. If a package script already covers the same role, do not add a duplicate config-derived candidate.

### 4.5 YAML rendering

Keep candidates as commented YAML in `.loam/verification/checks.yaml`, matching the real schema:

```yaml
# Detected: ruff.toml
# - id: lint-python
#   name: Ruff lint
#   level: linting
#   command: "ruff check ."
#   enabled: false
#   appliesTo:
#     - "**/*.py"
#
# - id: format-python
#   name: Ruff format check
#   level: formatting
#   command: "ruff format --check ."
#   enabled: false
#   appliesTo:
#     - "**/*.py"
```

Rules:

- Keep the active YAML valid and `checks: []` on fresh init.
- Escape commands safely, similar to the current `render_checks_yaml()` implementation.
- Use unique candidate IDs; disambiguate collisions deterministically.
- Do not add non-schema fields to candidate YAML.
- Preserve existing script candidate behavior where possible.

## 5. Verification skill integration

### 5.1 Keep the skill small and non-duplicative

Update `src/loam/templates/skills/verification/SKILL.md` rather than creating a separate skill.

- Add a concise instruction: if lint/format/type-check checks are missing or only present as disabled candidates, use the quality-check setup reference and ask the user before enabling anything.
- Keep detailed tool examples and mappings in one reference file:
  `src/loam/templates/skills/verification/references/quality-checks.md`
- Do not copy the full mapping table into multiple docs or skill files.
- The reference should contain only the decision procedure, guardrails, and common stack examples needed when candidates are absent.
- `checks.yaml` candidates are the canonical detected suggestions; avoid maintaining a second long command catalog in `SKILL.md`.

### 5.2 Agent behavior

The verification skill must instruct the agent to:

1. Read `checks.yaml`, detected tooling, and relevant project config.
2. If candidates exist, show the concrete proposal to the user:
   - “Detected Ruff. Enable `ruff check .` and `ruff format --check .` as verification checks?”
3. If no candidates exist but the project has a stack, ask whether to set up lint/format/type-check checks.
4. Only after user approval:
   - verify the command exists and runs in the project environment;
   - enable check-only commands;
   - set correct `level` and `appliesTo`;
   - set `verification.configured: true`;
   - run `loam verify` and `loam check`.
5. If the user declines, leave checks disabled/empty and do not keep asking in the same session.

Never put auto-fix commands in `checks.yaml`. Use commands such as `ruff check`, `ruff format --check`, `eslint`, `prettier --check`, and `tsc --noEmit`.

## 6. Files and changes required

### 6.1 Code

- `src/loam/core/discovery/discover.py`:
  - Extend marker detection only if needed for initial supported tools such as `analysis_options.yaml` or `.rustfmt.toml`.
- New helper, recommended: `src/loam/core/init/check_candidates.py`
  - Pure deterministic mapping from `DiscoveryResult` to check candidates.
  - Keep mapping logic out of `SKILL.md` and out of config parsing.
- `src/loam/core/init/renderers.py`:
  - Update `render_checks_yaml()` to render script candidates and tool candidates consistently.
  - Keep active YAML unchanged when no candidates are enabled.
- `src/loam/templates/skills/verification/SKILL.md`:
  - Add concise candidate/user-approval guidance.
- New file: `src/loam/templates/skills/verification/references/quality-checks.md`.
- `src/loam/templates/manifest.yaml`:
  - Add the new skill reference file as a copied skill asset.
- Update any generated template expectations only if template asset counts/checks require it.

### 6.2 Documentation

Update only where behavior changes:

- `docs/cli/init.md` — explain commented candidates from detected tooling.
- `docs/cli/verify.md` — briefly mention the agent asks before enabling candidates.
- `docs/configuration/verification-checks.md` — document candidate behavior, disabled state, and `appliesTo`.
- `docs/guides/verification.md` — explain empty vs detected project flow and user approval.
- `README.md` — update verification configuration wording if needed.

Avoid duplicating the full mapping table across docs. Link to the canonical reference or configuration page.

### 6.3 Tests

Add focused tests, preferably in `tests/test_init.py` and/or a new candidate test file:

- Empty project: no candidates written; active YAML still `checks: []`.
- Python project with `ruff.toml`: commented `lint-python` and `format-python` candidates with correct levels/globs.
- Node project with ESLint/Prettier config or scripts: candidates are generated, disabled, and no duplicate role candidates appear.
- Candidate commands are properly quoted in YAML.
- Existing `checks.yaml` in reconcile mode is preserved, not overwritten.
- New verification reference file is seeded into enabled skill roots.
- Existing tests still pass.

## 7. Do

- Keep detection deterministic, local, and offline.
- Write only commented, disabled candidates during fresh `init`.
- Prefer existing project scripts and configs over invented commands.
- Keep separate checks for linting, formatting, and type checking.
- Ask the user once, clearly, before enabling checks.
- Validate a command before setting `enabled: true`.
- Keep `SKILL.md` concise; load details through the reference file.
- Preserve user-editable files and existing init conflict semantics.
- Add tests and documentation for the new behavior.

## 8. Do not

- Do not auto-enable candidates, run tools during `init`, or install packages.
- Do not edit project lint/format configuration files.
- Do not add CLI prompts to `init` or `verify`.
- Do not make `loam verify` modify source files or run auto-fix commands from `checks.yaml`.
- Do not force a linter or formatter on an empty or unconfigured project.
- Do not guess a command when detection is ambiguous.
- Do not alter `checks.yaml` during reconcile if it already exists.
- Do not add unknown fields to the checks schema.
- Do not duplicate the complete command catalog in multiple skills/docs.
- Do not set `verification.configured: true` before a validated run.
- Do not change unrelated CLI commands or website behavior.

## 9. Acceptance criteria

- Fresh init on an empty directory produces no lint/format candidates and leaves verification unconfigured.
- Fresh init on a project with recognized tooling produces clear disabled candidates with valid YAML, level, command, and `appliesTo`.
- The verification skill asks the user before enabling checks and respects a decline.
- Enabled checks are check-only and produce real `loam verify` reports.
- Skill content stays concise with detailed guidance in one reference file.
- All Python tests, lint, type checks, docs checks, and website checks pass.
