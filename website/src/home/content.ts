/**
 * Single source of product facts for the home page.
 * Every entry was audited against the implemented CLI in this repo
 * (commands were run on a throwaway project); `source` records where
 * each fact was verified. If the CLI changes, edit this file only.
 *
 * Settled mismatches vs. the design/Overview:
 * - Foundation folder is `.loam/` (code), not `.agent-foundation/`.
 * - `sync` is a real command and is shown; maintenance is a skill
 *   (`project-maintenance`), not a command.
 * - `verify` flags `--task` and `--changed` are implemented.
 */

export const TAGLINE = 'Building the foundation for agent-driven software development.'
export const VERSION = '0.1.0' // src/loam/__init__.py
export const LICENSE = 'MIT' // LICENSE
export const REPO_URL = 'https://github.com/pugazhmukilan/Loam' // git remote origin
export const PYPI_URL = 'https://pypi.org/project/loam-foundation/' // published package
export const FIRST_COMMAND = 'loam init --dry-run' // README quick start; src/loam/cli/commands/init_cmd.py
export const INSTALL_HINT = 'pip install loam-foundation' // PyPI distribution; installs the loam CLI

export interface CommandDemo {
  id: string
  command: string
  steps: { title: string; detail: string }[]
  result: string
  note?: string
  source: string
}

export const COMMAND_DEMOS: CommandDemo[] = [
  {
    id: 'init',
    command: 'loam init',
    steps: [
      { title: 'Creating foundation', detail: 'config (1 new) · instructions (6 new) · context (6 new) · state (4 new)' },
      { title: 'Seeding workflows + skills', detail: 'workflows (9 new) · skills seeded to .agents/skills and .claude/skills · agent entry (3 new)' },
      { title: 'Discovery', detail: 'Project overview · Conventions · Architecture — pending, not invented' },
    ],
    result: 'Foundation ready',
    note: 'Report written to .loam/reports/initialization/ · Next: loam status',
    source: 'src/loam/cli/commands/init_cmd.py (real run, throwaway project)',
  },
  {
    id: 'status',
    command: 'loam status',
    steps: [
      { title: 'Foundation', detail: 'read-only health summary, version, enabled agents' },
      { title: 'Tasks (fresh foundation)', detail: '0 backlog · 0 active · 0 blocked · 0 done' },
      { title: 'Verification', detail: 'not run yet' },
    ],
    result: 'Next: loam task list',
    source: 'src/loam/cli/commands/status_cmd.py (real run after init)',
  },
  {
    id: 'task',
    command: 'loam task create --title "Add login validation" --priority high',
    steps: [
      { title: 'Task created', detail: 'TASK-001 · status backlog · priority high · .loam/tasks/backlog/TASK-001.md' },
      { title: 'Start work', detail: 'loam task update TASK-001 --status active → backlog -> active' },
      { title: 'Lifecycle', detail: 'backlog · active · blocked · completed — completion needs verification evidence' },
    ],
    result: 'Next: loam task show TASK-001',
    source: 'src/loam/cli/commands/task_cmd.py (real run)',
  },
  {
    id: 'verify',
    command: 'loam verify --task TASK-001',
    steps: [
      { title: 'Checks', detail: 'Scope: task TASK-001 · configured check passed' },
      { title: 'Summary', detail: '1 executed · 1 passed · 0 failed · 0 skipped' },
    ],
    result: 'Verification passed',
    note: 'Needs an enabled check in .loam/verification/checks.yaml · evidence is recorded even when checks fail',
    source: 'src/loam/cli/commands/verify_cmd.py (real run with one configured check)',
  },
  {
    id: 'check',
    command: 'loam check',
    steps: [
      { title: 'Categories', detail: 'Structure · Configuration · Instruction References · Agent Integration · Task Documents · Feature Maps · Skills · Workflows · Documentation' },
      { title: 'Summary (fresh foundation)', detail: '9 passed · 0 failed · 7 warnings — pending discovery, verification not configured' },
    ],
    result: 'Check passed · Next: loam status',
    source: 'src/loam/cli/commands/check_cmd.py (real run after init)',
  },
  {
    id: 'sync',
    command: 'loam sync --check',
    steps: [
      { title: 'Mode', detail: 'check (no files written)' },
      { title: 'Skills', detail: '11 in sync — .agents/skills mirrored with .claude/skills' },
    ],
    result: 'Skills in sync · Next: loam check',
    source: 'src/loam/cli/commands/sync_cmd.py (real run)',
  },
]

export const THREE_PARTS = [
  {
    title: 'Framework core',
    text: 'One canonical .loam/ foundation: instructions, context, state, tasks, features, workflows, and verification — all plain Markdown and YAML in your repo.',
    source: 'src/loam/templates/ · README "Foundation layout"',
  },
  {
    title: 'CLI',
    text: 'A local, deterministic command line — init, status, task, verify, check, sync — with no network calls, no LLM calls, and no hidden state.',
    source: 'pyproject.toml · src/loam/cli/',
  },
  {
    title: 'Agent integrations',
    text: 'AGENTS.md is the thin entry point every agent reads first; Claude and Copilot get managed blocks pointing back to it, and skills mirror across .agents/skills and .claude/skills.',
    source: 'src/loam/templates/adapters/ · README "Agent support"',
  },
] as const

export const TASK_LOOP = [
  { stage: 'Understand', detail: 'Read AGENTS.md, then only the foundation files relevant to the work.' },
  { stage: 'Clarify', detail: 'Ask when scope or requirements are ambiguous; record unknowns as pending.' },
  { stage: 'Plan', detail: 'Create a task with acceptance criteria before non-trivial changes.' },
  { stage: 'Implement', detail: 'Make the smallest coherent change that satisfies the criteria.' },
  { stage: 'Verify', detail: 'Run loam verify and record exactly what ran, passed, failed, or was skipped.' },
  { stage: 'Review', detail: 'Check the diff against the acceptance criteria; run loam check.' },
  { stage: 'Document', detail: 'Refresh context, feature maps, state, and docs that the change affects.' },
  { stage: 'Complete', detail: 'Close the task only with verification evidence on record.' },
] as const // generated AGENTS.md operating rules + .loam/workflows/implement-feature.md

export const FILE_TREE: { path: string; comment: string }[] = [
  { path: 'AGENTS.md', comment: 'canonical agent entry point — read this first' },
  { path: 'CLAUDE.md', comment: 'Claude entry + LOAM managed block' },
  { path: '.github/copilot-instructions.md', comment: 'Copilot instructions + LOAM managed block' },
  { path: '.agents/skills/', comment: 'shared skills for Codex, Copilot, OpenCode' },
  { path: '.claude/skills/', comment: 'Claude skills, mirrored with the shared root' },
  { path: '.loam/config/', comment: 'foundation.yaml + project.yaml' },
  { path: '.loam/instructions/', comment: 'engineering, coding, security, architecture, verification rules' },
  { path: '.loam/context/', comment: 'overview, architecture, conventions, constraints, glossary, decisions' },
  { path: '.loam/state/', comment: 'current state, active work, progress, handoffs' },
  { path: '.loam/tasks/', comment: 'backlog/ · active/ · completed/ · templates/' },
  { path: '.loam/features/', comment: 'feature index and feature maps' },
  { path: '.loam/workflows/', comment: '9 repeatable procedures (start-session … complete-task)' },
  { path: '.loam/verification/', comment: 'strategy.md · checks.yaml · reports/' },
  { path: '.loam/documentation/', comment: 'documentation index, changelog, maintenance log' },
  { path: '.loam/reports/', comment: 'initialization · validation · maintenance reports' },
] // verified against a real `loam init` run; README "Foundation layout"

export const PRINCIPLES = [
  { title: 'Assumptions are never treated as facts', detail: 'Record unknowns as pending investigation instead of inventing explanations.' },
  { title: 'Context is loaded on demand', detail: 'Load only the foundation files relevant to the current activity.' },
  { title: 'Checks record what ran, failed or was skipped', detail: 'Verification evidence is appended even when checks fail.' },
  { title: 'Destructive changes need your approval', detail: 'Ask before data loss, interface breaks, new dependencies, or architecture shifts.' },
] as const // generated AGENTS.md operating rules 2, 6, 8, 9

export const FOOTER_LINE = 'No memory loss · No hidden state · Just files doing their job'
