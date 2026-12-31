from __future__ import annotations

ROOT_HELP = """\
LOAM is an [loam.accent]agent foundation[/] CLI for AI-assisted software development.

It creates and maintains a shared, file-based workspace in [loam.path].loam/[/] so coding agents work from the same instructions, project context, tasks, workflows, verification checks, and skills. LOAM is deterministic and local: no network calls, no LLM calls, and no hidden state.

[loam.section]What it does[/]
LOAM sets up the foundation and keeps agent entry files connected to it. It tracks work as Markdown tasks, links tasks to features and verification, runs repeatable checks, records real evidence, and keeps reusable skills aligned between agent roots.

A typical lifecycle is: initialize the foundation with `init`, review state with `status`, track work with `task`, validate with `check`, run checks with `verify`, and mirror skills with `sync`.

[loam.section]How agents use it[/]
Coding agents start by reading [loam.path]AGENTS.md[/]. LOAM keeps that entry file small and links to deeper guidance in [loam.path].loam/[/]: project context, task files, workflows, verification strategy, and skills. [loam.path]CLAUDE.md[/] and GitHub Copilot instructions include managed blocks that point to [loam.path]AGENTS.md[/].

[loam.muted]Run `loam <command> --help` for details, options, and examples for a command.[/]
"""

ROOT_EPILOG = """\
[loam.section]Common workflows[/]
  [loam.example]loam init[/]                              Create a new foundation
  [loam.example]loam status[/]                            See current project state
  [loam.example]loam check[/]                             Validate foundation integrity
  [loam.example]loam task create --title "Add login"[/]  Start tracking work
  [loam.example]loam verify --task TASK-001[/]            Run task verification
  [loam.example]loam sync --check[/]                      Inspect skill synchronization

[loam.muted]Global options go before the command:[/] [loam.example]loam --cwd PROJECT status --json[/]
"""

INIT_SHORT_HELP = "Create the foundation, entry files, and agent skills."
INIT_HELP = """\
[loam.section]What it does[/]
Creates the [loam.path].loam/[/] foundation: instructions, context, tasks, features, workflows, verification configuration, reports, and reusable skills. It also creates or updates thin entry files for enabled agents: [loam.path]AGENTS.md[/], a managed block in [loam.path]CLAUDE.md[/] for Claude, and a managed block in [loam.path].github/copilot-instructions.md[/] for GitHub Copilot. New skills are seeded into the native skill roots of enabled agents.

[loam.section]When to use it[/]
- First-time setup of a repository or project.
- Re-running setup to restore missing foundation files and resume safely.
- Previewing changes with [loam.option]--dry-run[/] before writing anything.
- Adopting an existing [loam.path]AGENTS.md[/] with [loam.option]--merge-agents[/].

[loam.section]How agents use it[/]
Init does not invoke an agent. After init, coding agents read [loam.path]AGENTS.md[/] as the canonical entry point and follow its links into [loam.path].loam/[/]. Claude and Copilot read their managed blocks, which point them to [loam.path]AGENTS.md[/]. Agents then use `loam status` and `loam task list` to find work and `loam verify` to check it.

Existing files are preserved when they already match, reported as conflicts when they differ, and never overwritten silently. Re-running init is safe and resumes incomplete setup.
"""

INIT_EPILOG = """\
[loam.example]loam init[/]
[loam.example]loam --cwd C:\\path\\to\\project init --dry-run[/]
[loam.example]loam init --merge-agents --agents claude,codex[/]
[loam.example]loam init --agents all --json[/]
"""

STATUS_SHORT_HELP = "Show foundation health, progress, and current focus."
STATUS_HELP = """\
[loam.section]What it does[/]
Prints a read-only overview of the foundation: health, version, enabled agents and skill roots, project discovery status, task counts, feature map counts, the latest verification and check results, and anything that needs attention.

[loam.section]When to use it[/]
- At the start of a session to see where the project stands.
- After running `loam check` or `loam verify` to review the latest results.
- When you need one summary instead of reading files in [loam.path].loam/[/].

[loam.section]How agents use it[/]
Session-management and resume workflows run `loam status` to orient themselves before choosing a task. Agents read the Attention section first, then use `loam task list --status active` to see current work. Status never modifies files. Agents that need structured data pass [loam.option]--json[/] before parsing the output.

Status works without a full validation run; use `loam check` when you need to validate foundation integrity.
"""

STATUS_EPILOG = """\
[loam.example]loam status[/]
[loam.example]loam status --json[/]
[loam.example]loam --cwd C:\\path\\to\\project status[/]
"""

CHECK_SHORT_HELP = "Validate the foundation and report issues without changing files."
CHECK_HELP = """\
[loam.section]What it does[/]
Runs deterministic validation across the foundation: structure, configuration, instructions, agent entry blocks, agent skill consistency, task files, feature maps, skills, workflows, and documentation. It prints a summary with issue codes and paths, and writes a validation report under [loam.path].loam/reports/validation/[/].

[loam.section]When to use it[/]
- After editing files in [loam.path].loam/[/], tasks, features, context, or skills.
- Before handing work off or declaring a task complete.
- After `loam sync` or manual skill changes to confirm everything is consistent.
- In CI or scripts with [loam.option]--json[/] for machine-readable results.

[loam.section]How agents use it[/]
Agents run `loam check` to catch broken references, misplaced task files, missing instructions, and skill drift. They read the issue codes and paths, fix the reported problems, and rerun check until it passes. Check is read-only apart from writing its report and does not modify foundation content.

Exit code is 0 when validation passes (warnings and info do not fail) and 1 when validation errors are found.
"""

CHECK_EPILOG = """\
[loam.example]loam check[/]
[loam.example]loam check --json[/]
[loam.example]loam --cwd C:\\path\\to\\project check[/]
"""

TASK_SHORT_HELP = "Create, list, inspect, and update work items."
TASK_HELP = """\
[loam.section]What it does[/]
Manages Markdown task files stored by status under [loam.path].loam/tasks/[/]: backlog, active, and completed. Use the subcommands to create tasks, filter and list them, show a full task document, and update fields or move a task between statuses. Blocked work stays in the active folder with status `blocked`. Task IDs are allocated automatically and never reused.

[loam.section]When to use it[/]
- Turning planned work into tracked tasks with priorities and feature links.
- Finding the next task with `loam task list` or inspecting one with `loam task show`.
- Moving work through backlog, active, blocked, and completed.
- Linking tasks to feature maps so context stays connected.

[loam.section]How agents use it[/]
Agents use `loam task list` to select work and `loam task show ID` to read the full task before starting. They update status to active when work begins, add notes and evidence in the task document, and mark work complete only after verification passes. Moving a task to completed requires verification evidence unless [loam.option]--force[/] is explicitly used. Agents should move tasks with `loam task update`, not by manually moving task files.

Run `loam task <subcommand> --help` for details on a subcommand.
"""

TASK_EPILOG = """\
[loam.section]Typical flow[/]
  [loam.example]loam task create --title "Add login validation" --priority high[/]
  [loam.example]loam task list --status backlog,active[/]
  [loam.example]loam task show TASK-001[/]
  [loam.example]loam task update TASK-001 --status active[/]
  [loam.example]loam verify --task TASK-001[/]
  [loam.example]loam task update TASK-001 --status completed[/]
"""

TASK_CREATE_SHORT_HELP = "Create a new task in the backlog or active folder."
TASK_CREATE_HELP = """\
[loam.section]What it does[/]
Allocates the next task ID, renders a task template in [loam.path].loam/tasks/[/], warns when a [loam.option]--feature[/] ID is missing from the feature index, and prints the new task ID and location. By default tasks start in backlog with priority medium. Use [loam.option]--light[/] for a smaller task document. Use [loam.option]--acceptance-criteria[/] to seed the Acceptance Criteria section with checkable definitions of done; repeat the option or pass multiple lines for more than one criterion.

[loam.section]When to use it[/]
- When new work needs to be tracked before implementation starts.
- When a task is discovered during planning, review, or debugging.
- When you need a task that immediately starts as active.

[loam.section]How agents use it[/]
Agents create tasks for requested work that is not already tracked, then read the returned task document and fill in scope, acceptance criteria, and verification notes. Pass [loam.option]--acceptance-criteria[/] when the definition of done is already known so the task carries it from creation. Agents pass [loam.option]--feature[/] once per related feature so task and feature context stay linked. Task creation never starts implementation by itself.

After creating a task, read it with `loam task show ID`, complete any missing acceptance criteria and verification notes, then move it to active when work begins.
"""

TASK_CREATE_EPILOG = """\
[loam.example]loam task create --title "Add login validation" --acceptance-criteria "Invalid tokens are rejected"[/]
[loam.example]loam task create --title "Fix token refresh" --priority high --status active[/]
[loam.example]loam task create --title "Document API" --feature FEAT-001 --light[/]
"""

TASK_LIST_SHORT_HELP = "List tasks with optional status, priority, and feature filters."
TASK_LIST_HELP = """\
[loam.section]What it does[/]
Lists task files in a stable order grouped by status, showing each task ID, title, priority, and last-updated date. Results can be filtered by comma-separated statuses, a single priority, or a feature ID.

[loam.section]When to use it[/]
- To see the backlog, active work, blocked items, or completed history.
- Before choosing the next task to work on.
- To find tasks related to a feature map.

[loam.section]How agents use it[/]
Agents run `loam task list --status active` to see in-progress work and `loam task list --status backlog` to choose new work. Use `loam task show ID` to read a task before acting. With [loam.option]--json[/], agents get a structured list of task objects for filtering or reporting.
"""

TASK_LIST_EPILOG = """\
[loam.example]loam task list[/]
[loam.example]loam task list --status backlog,active --priority high[/]
[loam.example]loam task list --feature FEAT-001 --json[/]
"""

TASK_SHOW_SHORT_HELP = "Show a task document and its metadata."
TASK_SHOW_HELP = """\
[loam.section]What it does[/]
Prints the location and full Markdown document for one task, including metadata and all sections such as scope, acceptance criteria, notes, and verification evidence.

[loam.section]When to use it[/]
- Before starting, reviewing, or updating a task.
- When you need a task's acceptance criteria and verification notes.
- To inspect where a task is stored.

[loam.section]How agents use it[/]
Agents read the full task with `loam task show ID` before beginning work and use its acceptance criteria as the definition of done. After changes, agents should not rewrite frontmatter or move files manually; use `loam task update` and keep the task document updated with notes and evidence.

The task ID is the argument, for example `TASK-001`.
"""

TASK_SHOW_EPILOG = """\
[loam.example]loam task show TASK-001[/]
[loam.example]loam task show TASK-001 --json[/]
"""

TASK_UPDATE_SHORT_HELP = "Update task fields, features, or move it between statuses."
TASK_UPDATE_HELP = """\
[loam.section]What it does[/]
Updates a task's title, priority, status, or feature links and moves the task file to the correct folder when its status changes. Status changes update the task's `updated` timestamp. Completing a task is guarded: an active or blocked task must have verification evidence before it moves to completed, unless [loam.option]--force[/] is used. Feature operations use `add:ID` and `remove:ID` and update task frontmatter only; they do not edit the feature index. Run `loam check` to validate feature references.

[loam.section]When to use it[/]
- To mark a task active when work begins, blocked when waiting, or completed.
- To correct a title, priority, or status.
- To link or unlink feature maps.

[loam.section]How agents use it[/]
Agents change task state through this command so folders and frontmatter stay consistent. Run `loam verify --task ID` before marking a task completed and record the evidence in the task. Do not use [loam.option]--force[/] to bypass evidence unless the user explicitly asks. Agents may update status to blocked while waiting for a decision or external input.

Status values are backlog, active, blocked, and completed. Default priority values are low, medium, high, and critical.
"""

TASK_UPDATE_EPILOG = """\
[loam.example]loam task update TASK-001 --status active[/]
[loam.example]loam task update TASK-001 --priority high --title "Clarify login validation"[/]
[loam.example]loam task update TASK-001 --feature add:FEAT-002 --feature remove:FEAT-001[/]
[loam.example]loam task update TASK-001 --status completed[/]
"""

VERIFY_SHORT_HELP = "Run configured verification checks and record evidence."
VERIFY_HELP = """\
[loam.section]What it does[/]
Runs verification checks defined in [loam.path].loam/verification/checks.yaml[/], captures commands, exit codes, timing, and output according to strategy, and writes a report under [loam.path].loam/verification/reports/[/]. With [loam.option]--task[/], selects the checks listed in that task's frontmatter `checks` list (or all enabled checks when the list is empty) and appends a concise evidence entry to the task document. Evidence records real results, including failures.

[loam.section]When to use it[/]
- Before marking a task or feature complete.
- After code or configuration changes that need validation.
- For a targeted check with [loam.option]--task[/].
- For changed files only with [loam.option]--changed[/] and optionally [loam.option]--base[/].

[loam.section]How agents use it[/]
Agents read task acceptance criteria and [loam.path].loam/verification/strategy.md[/], run `loam verify --task ID`, inspect failed checks and failure output, fix problems, and rerun. Agents must not claim a check was run unless it appears in verification output or a report. Task evidence is appended even when checks fail so the history is truthful.

Exit code is 0 when selected checks pass, 1 when a check fails, errors, or times out, and 2 when verification cannot run. Use [loam.option]--json[/] for structured results.
"""

VERIFY_EPILOG = """\
[loam.example]loam verify[/]
[loam.example]loam verify --task TASK-001[/]
[loam.example]loam verify --changed --base main[/]
[loam.example]loam verify --task TASK-001 --json[/]
"""

SYNC_SHORT_HELP = "Mirror skills between agent roots and refresh managed entry blocks."
SYNC_HELP = """\
[loam.section]What it does[/]
Reconciles skills between the canonical root [loam.path].agents/skills/[/] and the Claude root [loam.path].claude/skills/[/], using recorded content hashes to detect which side changed. It copies non-conflicting changes in both directions and refreshes LOAM's managed blocks in entry files. The command never deletes or overwrites skills when both sides changed differently: those are reported as conflicts.

[loam.section]When to use it[/]
- After adding, editing, or removing a skill in either skill root.
- When `loam check` reports skill inconsistency.
- When a managed entry block is missing or stale.
- To preview pending work without writing with [loam.option]--check[/].

[loam.section]How agents use it[/]
Agents should inspect with `loam sync --check` and only run a writing sync when skill synchronization is part of the requested work or the project workflow calls for it. If conflicts are reported, agents report the conflicting skill and ask before choosing a side. [loam.option]--prefer agents[/] or [loam.option]--prefer claude[/] resolves conflicts by taking that side and should be used only after review.

Exit code is 0 when synced or nothing is pending, and 1 when conflicts remain.
"""

SYNC_EPILOG = """\
[loam.example]loam sync --check[/]
[loam.example]loam sync[/]
[loam.example]loam sync --prefer agents[/]
[loam.example]loam sync --check --json[/]
"""

CWD_HELP = "Project directory to work in. Defaults to the current directory."
JSON_HELP = (
    "Print machine-readable JSON in a single envelope. Payloads include "
    "project-relative paths and next-step hints. Recommended for scripts and agents."
)
VERSION_HELP = "Show the LOAM version and exit."
HELP_OPTION_HELP = "Show this help message and exit."

INIT_OPTIONS = {
    "dry_run": "Plan and report what would change without writing files.",
    "merge_agents": "Merge LOAM guidance into an existing AGENTS.md instead of reporting a conflict.",
    "agents": "Comma-separated agents to enable: claude, codex, copilot, opencode, or all. Fresh and resume runs default to all four; reconcile keeps existing agents and adds any listed.",
}

VERIFY_OPTIONS = {
    "task": "Run checks applicable to this task ID and append evidence to the task.",
    "changed": "Run only checks applicable to files changed in git.",
    "base": "Git base ref for changed-file selection; implies --changed. If omitted, uses local working-tree changes.",
}

SYNC_OPTIONS = {
    "check": "Report pending sync work and conflicts without writing any files.",
    "prefer": "Resolve conflicts from one side: agents or claude. Use only after reviewing conflicts.",
}

TASK_CREATE_OPTIONS = {
    "title": "Task title. If omitted, the task is created with a placeholder title to edit later.",
    "priority": "Priority level: low, medium, high, or critical. Defaults to medium.",
    "status": "Initial status: backlog or active. Defaults to backlog.",
    "acceptance_criteria": "Acceptance criterion for the task's Acceptance Criteria section. Repeat the option or pass multiple lines for more than one criterion.",
    "feature": "Feature ID to link, such as FEAT-001. Repeat the option to link multiple features.",
    "light": "Use the lightweight task template with fewer sections.",
}

TASK_LIST_OPTIONS = {
    "status": "Comma-separated statuses to include: backlog, active, blocked, completed.",
    "priority": "Only include tasks with this priority: low, medium, high, or critical.",
    "feature": "Only include tasks linked to this feature ID.",
}

TASK_UPDATE_OPTIONS = {
    "title": "New task title.",
    "priority": "New priority: low, medium, high, or critical.",
    "status": "New status: backlog, active, blocked, or completed. Moves the task file to the matching folder.",
    "feature": "Feature operation as add:ID or remove:ID. Repeat the option for multiple operations.",
    "force": "Bypass the completion evidence guard. Use only when explicitly intended.",
}

HELP_SHORT_HELP = "Show detailed guidance for a command."
HELP_HELP = """\
[loam.section]What it does[/]
Shows the longer reference for a command: what it does, when to use it, and how agents use it. Pass one or more command words, for example `loam help task create`.

[loam.section]When to use it[/]
- When the short `--help` summary is not enough.
- When you need the full explanation of a command's purpose and agent workflow.

[loam.section]How agents use it[/]
Agents can read `loam help <command>` to understand intended workflows without opening source files. For machine-readable output use the command's `[loam.option]--json[/]` flag instead.
"""

HELP_OPTIONS = {
    "topic": "Command to describe, for example: init, status, task create.",
}
