---
title: Architecture
description: How the CLI, the .loam foundation, agent adapters, and this documentation site are separated.
---

# Architecture

LOAM has three independent concerns in this repository.

| Concern | Location | Responsibility |
| --- | --- | --- |
| CLI | `src/loam/` | Commands, discovery, tasks, verification, and templates |
| Documentation | `docs/` | Documentation pages and navigation |
| Website | `website/` | Presentation of the documentation |

The CLI does not import the website. Documentation pages do not contain React components or layout rules. The website reads `docs/` and renders it.

Inside the CLI package:

- `src/loam/cli/` is the command line, help text, and terminal presentation.
- `src/loam/core/` is discovery, initialization, tasks, checks, verification, and skill sync.
- `src/loam/templates/` is the starter foundation copied into a project.

## Foundation layout

`loam init` creates this structure in the target project:

```text
.
├── AGENTS.md
├── CLAUDE.md
├── .github/copilot-instructions.md
├── .agents/skills/
├── .claude/skills/
└── .loam/
    ├── config/
    ├── instructions/
    ├── context/
    ├── state/
    ├── tasks/
    ├── features/
    ├── workflows/
    ├── verification/
    ├── documentation/
    ├── tools/
    └── reports/
```

| Path | Role |
| --- | --- |
| `AGENTS.md` | Canonical agent entry point. |
| `CLAUDE.md` | Claude entry, including a LOAM managed block when Claude is enabled. |
| `.github/copilot-instructions.md` | Copilot instructions, including a LOAM managed block when Copilot is enabled. |
| `.agents/skills/` | Shared skills for Codex, Copilot, and OpenCode. |
| `.claude/skills/` | Claude skills, mirrored with the shared root by `loam sync`. |
| `.loam/config/` | `foundation.yaml` and `project.yaml`. |
| `.loam/instructions/` | Engineering, coding, security, architecture, documentation, and verification rules. |
| `.loam/context/` | Overview, architecture, conventions, constraints, glossary, and decisions. |
| `.loam/state/` | Current state, active work, progress, and handoffs. |
| `.loam/tasks/` | Backlog, active, completed, and task templates. Blocked tasks stay in `active/`. |
| `.loam/features/` | Feature index and feature maps. |
| `.loam/workflows/` | Repeatable procedures for common activities. |
| `.loam/verification/` | Strategy, `checks.yaml`, and verification reports. |
| `.loam/documentation/` | Documentation index, changelog, and maintenance log for the target project. |
| `.loam/tools/` | Project-local tool notes. |
| `.loam/reports/` | Initialization, validation, and maintenance reports. |

Managed blocks are marked with `<!-- loam:begin -->` and `<!-- loam:end -->`. LOAM updates the block and leaves surrounding user content in place.

## Modules

The foundation config records these modules: entry, instructions, context, state, tasks, features, skills, workflows, verification, documentation, tools, and reports.

## Workflows and skills

Starter workflows cover starting a session, creating a task, implementing a feature, fixing a bug, reviewing code, verifying changes, updating documentation, completing a task, and handing off a session.

Starter skills cover project discovery, task planning, implementation, debugging, code review, testing, verification, refactoring, documentation maintenance, project maintenance, and session management.

## Related documentation

- [Project Config](../configuration/project-config)
- [Core Concepts](./core-concepts)
- [Documentation Site](../development/documentation-site)
