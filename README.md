<p align="center">
  <img src="image.png" alt="LOAM" width="442">
</p>

<p align="center">
  <strong>Building the foundation for agent-driven software development.</strong><br>
  <code>v0.1.0</code> · local · no LLM calls
</p>

---

LOAM is a local, deterministic CLI that installs and maintains a shared
workspace for AI coding agents inside a software project. It gives every agent
one place to find project instructions, context, tasks, workflows, verification
checks, and reusable skills.

No network calls. No LLM calls. No hidden state. Everything lives in your
repository as readable Markdown, YAML, and agent entry files.

## Contents

- [Why LOAM?](#why-loam)
- [How LOAM solves it](#how-loam-solves-it)
- [How it works](#how-it-works)
- [Installation](#installation)
- [Quick start](#quick-start)
- [Command overview](#command-overview)
- [Command reference](#command-reference)
- [Foundation layout](#foundation-layout)
- [Agent support](#agent-support)
- [Verification configuration](#verification-configuration)
- [JSON output and automation](#json-output-and-automation)
- [Exit codes](#exit-codes)
- [Terminal behavior](#terminal-behavior)
- [Development](#development)
- [Documentation website](#documentation-website)
- [License](#license)

## Why LOAM?

AI coding agents are powerful, but they usually start every session without
shared project memory. Each agent has its own instructions, context window,
task habits, and skill setup. Teams end up repeating the same guidance in
several files, losing decisions between sessions, and trusting agents that say
"tests passed" without a durable record.

LOAM addresses that by installing one versioned foundation inside the project
and keeping every agent pointed at it.

| Problem | How LOAM helps |
| --- | --- |
| Agents start blind and rediscover the project every session. | Seeds a structured `.loam/` workspace with project context, instructions, state, and workflows. |
| Each agent tool wants its own instructions and skills. | Writes thin entry files for Claude, Codex, Copilot, and OpenCode, and keeps shared skills mirrored between skill roots. |
| Guidance drifts between documents. | Keeps one canonical foundation and validates structure, references, tasks, features, and agent integration with `loam check`. |
| Work is forgotten, vague, or unverifiable. | Tracks Markdown tasks through a real lifecycle with priorities, feature links, acceptance sections, and a completion evidence guard. |
| "It passed" is not backed by evidence. | `loam verify` runs configured checks, captures commands, exit codes, timing, and output, and writes reports and task evidence. |
| Existing project files get overwritten silently. | `init` previews plans with `--dry-run`, reports conflicts, preserves existing content, and treats managed blocks safely. |

## How LOAM solves it

LOAM is built around a small set of principles:

- **One canonical foundation.** `.loam/` is the source of truth. `AGENTS.md` is
  the short entry point that tells agents what to read and which workflow or
  skill to use.
- **Thin, technology-independent adapters.** LOAM does not require a specific
  language or framework. Discovery looks for common Python, Node, Go, and Rust
  signals, records what it found conservatively, and marks unknowns as pending.
- **Make work visible.** Tasks are Markdown files with frontmatter, stored by
  status. Feature maps and tasks can reference each other so context stays
  connected.
- **Make verification honest.** Configured checks run through `loam verify`.
  Results include failures, timeouts, and skipped checks. Evidence is recorded
  even when checks fail.
- **Write safely.** `init` and `sync` detect existing content and conflicts
  instead of silently overwriting user files. `--dry-run` and `--check` preview
  work without writing.
- **Stay local and deterministic.** LOAM does not call models, contact remote
  services, or maintain a hidden database. The repository contains the state.

## How it works

A typical LOAM lifecycle looks like this:

1. **`loam init`** creates `.loam/`, seeds starter content, and connects the
   enabled agent entry points.
2. **`loam status`** gives agents and developers a read-only orientation:
   foundation health, discovery state, task counts, latest results, attention
   items, and a suggested next command.
3. **`loam task ...`** turns planned work into tracked, linked, inspectable
   tasks.
4. **`loam verify ...`** runs configured project checks and records real
   evidence in reports and task files.
5. **`loam check`** validates the foundation itself and reports broken
   references, missing files, malformed configuration, or drift.
6. **`loam sync`** reconciles skills between agent skill roots and refreshes
   LOAM's managed entry blocks.

Coding agents are expected to read `AGENTS.md` first, follow its reading guide
for the current activity, use the relevant workflow and skill, update task
state, and never claim verification that did not happen.

## Installation

Requirements:

- Python 3.11+
- Git is optional, but enables repository detection and `--changed` verify
  selection.

Install from [PyPI](https://pypi.org/project/loam-foundation/):

```bash
pip install loam-foundation
loam --version
```

The PyPI distribution is named `loam-foundation`; it installs the `loam`
command and the `loam` Python package. No repository clone or checkout is
required.

For an isolated global CLI install:

```bash
pipx install loam-foundation
# or
uv tool install loam-foundation
```

From a source checkout with [`uv`](https://docs.astral.sh/uv/):

```bash
uv sync
uv run loam --version
```

Or install a source checkout in editable mode into the current environment:

```bash
pip install -e .
loam --version
```

To run LOAM against another directory, pass the global option before the
command:

```bash
loam --cwd /path/to/project status
```

## Quick start

```bash
# Preview what init would change without writing anything
loam init --dry-run

# Create the foundation and agent entry files
loam init

# Check project health and see the next suggested command
loam status

# Inspect the foundation
loam check

# Create and track work
loam task create --title "Add login validation" --priority high
loam task list
loam task show TASK-001

# Start work
loam task update TASK-001 --status active

# Configure checks in .loam/verification/checks.yaml, then run them
loam verify --task TASK-001

# Mark the task complete once verification evidence exists
loam task update TASK-001 --status completed
```

`loam verify` needs at least one enabled check in
`.loam/verification/checks.yaml`. The generated file includes commented
examples and candidate checks discovered from the project.

## Command overview

| Command | What it is used for | Writes files? |
| --- | --- | --- |
| `loam init` | Create the foundation, entry files, and agent skills. | Yes |
| `loam status` | See foundation health, project progress, and the next command. | No |
| `loam task` | Create, list, inspect, and update tracked work items. | Yes, when creating or updating tasks |
| `loam verify` | Run configured checks and record evidence. | Reports and task evidence |
| `loam check` | Validate the foundation and report issues. | Validation report only |
| `loam sync` | Mirror skills between agent roots and refresh managed entry blocks. | Yes |
| `loam help` | Read detailed guidance for a command. | No |

Every command supports `loam <command> --help` for a quick option summary and
`loam help <command>` for the longer explanation of purpose, usage, and agent
workflow.

Global options go before the command:

```text
loam [--cwd PATH] [--json] <command> [options]
```

| Option | Description |
| --- | --- |
| `--cwd PATH` | Project directory to work in. Defaults to the current directory. |
| `--json` | Print machine-readable JSON in a single envelope. |
| `--version` | Show the LOAM version and exit. |
| `--help`, `-h` | Show help and exit. |

## Command reference

### `loam init`

Create the `.loam/` foundation and connect enabled agent entry points.

```bash
loam init [--dry-run] [--merge-agents] [--agents LIST] [--json]
```

`init` creates the foundation modules (configuration, instructions, context,
state, tasks, features, workflows, verification, documentation, tools, reports,
and skills) and seeds starter files. It also writes:

- `AGENTS.md` as the canonical agent entry point
- a managed block in `CLAUDE.md` when Claude is enabled
- a managed block in `.github/copilot-instructions.md` when Copilot is enabled
- starter skills into `.agents/skills/` and/or `.claude/skills/`, depending on
  enabled agents

| Option | Description |
| --- | --- |
| `--dry-run` | Build and show the complete plan without writing anything. Never prompts. |
| `--merge-agents` | Merge LOAM guidance into an existing `AGENTS.md` instead of reporting a conflict. Existing user content is preserved. |
| `--agents LIST` | Comma-separated agents to enable: `claude`, `codex`, `copilot`, `opencode`, or `all`. Fresh and resume runs default to all four; during reconcile, omitting the flag preserves current agents and passing it adds to them. |
| `--json` | Print a machine-readable result envelope. |

On a reconcile run, `--agents` only adds agents; it does not disable an already enabled agent.

Safe initialization behavior:

- Existing matching files stay unchanged.
- Differing files inside `.loam/` are preserved during reconcile/resume instead
  of being overwritten.
- A differing root `AGENTS.md` is reported as a conflict unless merged or
  handled interactively.
- Managed blocks in `CLAUDE.md` and Copilot instructions are updated without
  removing surrounding user content.
- Re-running `init` is safe and resumes missing foundation files.
- In interactive terminals, a differing `AGENTS.md` offers merge, keep, or
  cancel. In non-interactive/piped runs, LOAM never prompts and reports the
  conflict instead.
- `--dry-run` shows mode, enabled agents, skill roots, file and directory
  counts, module-level plan counts, entry file actions, conflicts, and
  discovery state, then ends with `Nothing was written`.

Examples:

```bash
loam init
loam init --dry-run
loam init --merge-agents
loam init --agents claude,codex
loam --cwd ./my-project init --dry-run --json
```

### `loam status`

Show a read-only view of where the project stands.

```bash
loam status [--json]
```

`status` summarizes foundation health, version, enabled agents and skill roots,
project discovery, task counts, feature map state, latest verification and check
results, attention items, and a suggested next command. It never modifies files.

The suggested `Next` command follows the first applicable rule:

1. Not initialized → `loam init`
2. Blocked tasks exist → `loam task list --status blocked`
3. Last verification failed → `loam verify`
4. Otherwise → `loam task list`

### `loam task`

Manage Markdown task files in `.loam/tasks/`. Tasks move through `backlog`,
`active`, `blocked`, and `completed`. Blocked tasks remain in the active folder
with status `blocked`. Task IDs are allocated automatically and never reused.

#### `loam task create`

```bash
loam task create [--title TEXT] [--priority LEVEL] [--status STATUS]
                 [--acceptance-criteria TEXT]... [--feature FEATURE]...
                 [--light] [--json]
```

Create a task in the backlog or active folder.

| Option | Description |
| --- | --- |
| `--title TEXT` | Task title. Defaults to `Untitled Task`. |
| `--priority LEVEL` | `low`, `medium`, `high`, or `critical`. Defaults to `medium`. |
| `--status STATUS` | Initial status: `backlog` or `active`. Defaults to `backlog`. |
| `--acceptance-criteria TEXT` | Optional criterion for the task's `Acceptance Criteria` section. Repeat the option or pass multiple lines for more than one criterion. Plain lines become `- [ ]` checklist items; existing checkbox items are preserved. |
| `--feature FEATURE` | Link a feature ID such as `FEAT-001`. Repeat to link multiple features. |
| `--light` | Use the smaller task template with fewer sections. |
| `--json` | Print machine-readable output. |

Providing `--acceptance-criteria` at creation seeds the definition of done so the
task is readable by the next agent immediately. Without it, the template
placeholder stays in place until criteria are filled in with `loam task show` and
a manual edit.

#### `loam task list`

```bash
loam task list [--status LIST] [--priority LEVEL] [--feature FEATURE] [--json]
```

List tasks in a stable order, optionally filtered by comma-separated statuses,
one priority, or a feature ID.

```bash
loam task list --status backlog,active --priority high
loam task list --feature FEAT-001 --json
```

#### `loam task show`

```bash
loam task show ID [--json]
```

Show one task's metadata and Markdown sections in a readable layout. The task
ID is the argument, for example `TASK-001`.

#### `loam task update`

```bash
loam task update ID [--title TEXT] [--priority LEVEL] [--status STATUS]
                    [--feature OPERATION]... [--force] [--json]
```

Update a task and move its file when the status changes.

| Option | Description |
| --- | --- |
| `--title TEXT` | New task title. |
| `--priority LEVEL` | New priority: `low`, `medium`, `high`, or `critical`. |
| `--status STATUS` | New status: `backlog`, `active`, `blocked`, or `completed`. |
| `--feature OPERATION` | `add:ID` or `remove:ID`. Repeat for multiple feature changes. |
| `--force` | Bypass the completion evidence guard. Use only when explicitly intended. |
| `--json` | Print machine-readable output. |

Completion is guarded: an active or blocked task cannot move to `completed`
without verification evidence, unless `--force` is used. Prefer
`loam verify --task ID` before completing work.

```bash
loam task update TASK-001 --status active
loam task update TASK-001 --feature add:FEAT-002 --feature remove:FEAT-001
loam task update TASK-001 --status completed
```

### `loam verify`

Run configured verification checks and record what really happened.

```bash
loam verify [--task ID] [--changed] [--base REF] [--json]
```

Checks are defined in `.loam/verification/checks.yaml`. `verify` runs the
selected checks, captures each command, exit code, duration, and output
according to the configured timeout, and writes a verification report under
`.loam/verification/reports/`.

| Option | Description |
| --- | --- |
| `--task ID` | Select enabled checks listed in the task's frontmatter `checks:` list (all enabled checks when the list is empty) and append an evidence entry to the task document. |
| `--changed` | Select enabled checks whose `appliesTo` patterns match files changed in git, plus checks without `appliesTo`. |
| `--base REF` | Git base ref for changed-file selection; implies `--changed`. |
| `--json` | Print machine-readable results. |

`--task` cannot be combined with `--changed` or `--base`.

Results use these statuses: `passed`, `failed`, `error`, `timeout`, and
`skipped`. The human view and JSON use `skipped`; the Markdown report table
labels skipped checks `Not Required`.

Evidence is appended to the task even when checks fail, so history stays
truthful. Exit code is `0` when selected checks pass, `1` when a check fails,
errors, or times out, and `2` when verification cannot run (for example, no
enabled checks or invalid task selection).

```bash
loam verify
loam verify --task TASK-001
loam verify --changed --base main
loam verify --task TASK-001 --json
```

### `loam check`

Validate the foundation and report issues without changing foundation content.

```bash
loam check [--json]
```

`check` validates structure, configuration, instruction references, agent entry
blocks and integration, task documents, feature maps, skills, workflows, and
documentation. It prints a categorized summary, issues with codes and paths,
and writes a report under `.loam/reports/validation/`.

- Exit code `0` when validation passes; warnings may still be reported.
- Exit code `1` when validation failures are found.
- Read-only apart from writing the validation report.

```bash
loam check
loam check --json
```

### `loam sync`

Reconcile skills between the shared root `.agents/skills/` and Claude's root
`.claude/skills/`, and refresh LOAM's managed entry blocks.

```bash
loam sync [--check] [--prefer SIDE] [--json]
```

`sync` records content hashes so it can tell which side changed. One-sided
changes are copied to the other side. If both sides changed differently, LOAM
reports a conflict and does not delete or overwrite either side unless you
explicitly choose a preference.

| Option | Description |
| --- | --- |
| `--check` | Report pending sync work and conflicts without writing files. |
| `--prefer SIDE` | Resolve conflicts from `agents` or `claude`. Use only after reviewing conflicts. |
| `--json` | Print machine-readable output. |

Exit code is `0` when synced or nothing is pending; `--check` exits `1` when
pending work exists, and a writing sync exits `1` when conflicts remain.

```bash
loam sync --check
loam sync
loam sync --prefer agents
loam sync --check --json
```

### `loam help`

Read the longer reference for a command: what it does, when to use it, and how
agents use it.

```bash
loam help init
loam help task
loam help task create
loam help verify
```

Use `loam <command> --help` for the short usage and option reference.

## Foundation layout

After `loam init`, a project looks like this:

```text
.
├── AGENTS.md                         # canonical agent entry point
├── CLAUDE.md                         # Claude entry + LOAM managed block
├── .github/
│   └── copilot-instructions.md       # Copilot instructions + LOAM managed block
├── .agents/
│   └── skills/                       # shared skills for Codex, Copilot, OpenCode
├── .claude/
│   └── skills/                       # Claude skills, mirrored with shared root
└── .loam/
    ├── config/
    │   ├── foundation.yaml           # managed foundation metadata
    │   └── project.yaml              # discovered/editable project info
    ├── instructions/                 # engineering, coding, security, architecture, docs, verification rules
    ├── context/                      # project overview, architecture, conventions, constraints, glossary, decisions
    ├── state/                        # current state, active work, progress, handoffs
    ├── tasks/
    │   ├── backlog/
    │   ├── active/                   # active and blocked tasks live here
    │   ├── completed/
    │   └── templates/                # default and light task templates
    ├── features/                     # feature index and feature maps
    ├── workflows/                    # repeatable procedures for common activities
    ├── verification/
    │   ├── strategy.md
    │   ├── checks.yaml               # configured verification checks
    │   └── reports/                  # verification run reports
    ├── documentation/                # documentation index, changelog, maintenance log
    ├── tools/                        # project-local tools and references
    └── reports/
        ├── initialization/
        ├── validation/
        └── maintenance/
```

Starter content is intentionally a starting point. Context files such as
architecture and constraints begin as pending investigation until the project
fills them in. LOAM does not invent facts it did not discover.

## Agent support

`--agents` accepts `claude`, `codex`, `copilot`, `opencode`, or `all`. Fresh and
resume runs default to all four; on reconcile, omitting the flag preserves the
currently enabled agents and passing it adds to them.

| Agent | Entry file | Skill root |
| --- | --- | --- |
| Claude | `AGENTS.md` + managed block in `CLAUDE.md` | `.claude/skills/` |
| Codex | `AGENTS.md` | `.agents/skills/` |
| GitHub Copilot | `AGENTS.md` + managed block in `.github/copilot-instructions.md` | `.agents/skills/` |
| OpenCode | `AGENTS.md` | `.agents/skills/` |

`AGENTS.md` is always the thin canonical guide. Claude and Copilot also receive
managed blocks that point them back to `AGENTS.md`. If both Claude and a
non-Claude agent are enabled, LOAM maintains both skill roots and can mirror
changes with `loam sync`.

## Verification configuration

Verification checks live in `.loam/verification/checks.yaml`. A minimal example:

```yaml
schemaVersion: 1
defaults:
  timeoutMs: 300000
checks:
  - id: tests
    name: Unit tests
    level: unit-testing
    description: Run the test suite.
    command: "pytest -q"
    enabled: true
    appliesTo:
      - "src/**"
      - "tests/**"
    cwd: "."
    timeoutMs: 120000
```

Check levels include static analysis, formatting, linting, type checking, unit
testing, integration testing, runtime testing, end-to-end testing, regression
testing, and architecture validation. `appliesTo` patterns are used only by
`loam verify --changed`. Task-specific selection (`loam verify --task ID`)
uses the task's frontmatter `checks:` list instead. `loam init` creates
`checks.yaml` with `checks: []` and commented, disabled candidates from
detected scripts and tooling configuration. Candidates are never auto-enabled:
the verification skill suggests relevant check kinds—including lint,
formatting, type-checking, and tests when evidence such as test files
exists—and asks the user before adding or enabling anything. The agent edits
`checks.yaml` after approval, while project tool configs (such as Ruff, ESLint,
or Prettier files) remain project-owned and are never edited by LOAM.

## JSON output and automation

Pass `--json` globally or on a command to get a single machine-readable
envelope on stdout. In JSON mode, human UI output is suppressed.

```bash
loam --cwd ./project --json status
loam check --json
loam task list --json
loam verify --task TASK-001 --json
```

Envelope shape:

```json
{
  "command": "status",
  "ok": true,
  "exitCode": 0,
  "data": {},
  "errors": []
}
```

Errors include stable `code`, `message`, optional `hint`, optional `path`, and
the command's `exitCode`. This makes LOAM suitable for CI jobs, scripts, and
agent tool loops.

JSON payloads are location-aware: records that refer to files or directories
carry project-relative, POSIX-style `path` fields alongside their existing
data, so scripts never need to guess where something lives under `.loam/` or
the configured skill roots. Additions are backward-compatible.

| Command | Location and guidance fields |
| --- | --- |
| `status` | `project.path`, `foundation.path`, `agents.entrypoints[]` (`agent`, `path`), `discovery.documents[].path`, `tasks.path`, `tasks.templatesPath`, `features.indexPath`, `features.mapsPath`, `verification.checksPath`, `verification.strategyPath`, `verification.reportsPath`, `integrity.reportsPath`, `current.statePath`, `current.handoffsPath`, `reports.directories`, and `next` (`command`, `path`). |
| `task create` / `task show` / `task update` | `path`, `template`, `templatePath`, `featureIndexPath`, `featurePaths[]` (`id`, `path`, `exists`, `inIndex`), `checksPath`, and `next` (`command`, `path`). `task update` repeats these for `previous`. |
| `task list` | Each item includes `path`. |
| `verify` | `checksPath`, `reportsPath`, `reportPath`, `taskPath` (when `--task` is used), and `results[].definitionPath`. |
| `check` | Findings include `path` when tied to a file, plus `reportPath` and `next` (`command`, `path`). |
| `sync` | `foundationPath`, `skillRoots`, `inSyncPaths`, `skillActions[]`/`conflicts[]` with `sourcePath`, `targetPath`, and `paths`, and `entryActions[].path`. |
| `init` | `foundationPath`, `directories`, path lists for `created`/`updated`/`preserved`, `conflicts[].path`, `seededSkills`/`existingSkills` paths, and `reportPath`. |

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Success, or no failures/pending work for that command. |
| `1` | Conflicts, validation failures, failed, errored, or timed-out verification, or pending work under `sync --check`. |
| `2` | Usage error, invalid configuration, or another structured LOAM error. |

## Terminal behavior

The human CLI uses a consistent rail layout, a local-friendly palette, and
wide/narrow terminal handling. It also respects:

| Setting | Effect |
| --- | --- |
| `NO_COLOR` | Disable ANSI color while keeping layout. |
| `LOAM_ASCII=1` | Use ASCII glyphs and the plain `LOAM` fallback title. |
| `LOAM_NO_PROMPT=1` | Never prompt interactively. |
| `LOAM_LIGHT_TERMINAL=1` | Use the light-terminal color fallback. |
| `COLUMNS` | Override layout width (capped at 88 columns). |

When output is piped or not a TTY, prompts are disabled automatically. Use
`loam <command> --json` when another program needs stable data.

## Development

```bash
uv sync
uv run pytest
uv run mypy src
uv run ruff check src tests
```

The project is implemented with Python 3.11+, Typer, Rich, Pydantic, PyYAML,
and Questionary. The CLI is in `src/loam/cli/`; core logic, discovery,
validation, tasks, verification, and skill synchronization live in
`src/loam/core/`; starter content and manifests live in `src/loam/templates/`.

## Documentation website

The CLI, the documentation, and the website are separate. User-facing docs live in [`docs/`](docs/) as Markdown plus [`docs/docs.json`](docs/docs.json). The React app in [`website/`](website/) only renders that source. Changing a page does not require a React change, and the Python package does not import the website.

```bash
pnpm --dir website install
pnpm --dir website dev
pnpm --dir website run docs:check
pnpm --dir website build
```

## License

MIT License. See [LICENSE](LICENSE) for details.
