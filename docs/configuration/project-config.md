---
title: Project Config
description: The foundation.yaml and project.yaml files written into .loam/config/.
---

# Project Config

`loam init` writes two YAML files in `.loam/config/`. Both use `schemaVersion: 1`.

## foundation.yaml

This file is the managed description of the installed foundation.

| Area | What it records |
| --- | --- |
| `foundation` | Name, foundation version, initialization and update timestamps, and layout paths. The layout root is `.loam` and the agents file is `AGENTS.md`. |
| `adapters` | Enabled agents, entrypoint paths, skill roots, and the content hashes used by `loam sync`. |
| `modules` | Foundation modules that were installed. |
| `settings.task` | Task id prefix and padding. Defaults are `TASK` and `3`. |
| `settings.features` | Feature id prefix and padding. Defaults are `FEAT` and `3`. |
| `settings.output.color` | Color mode. The default is `auto`. |
| `assets` | Path, asset id, edit policy, and checksum for managed starter files. |

Do not invent new agent names in this file. Enabled agents are `claude`, `codex`, `copilot`, and `opencode`, chosen at `loam init --agents` or preserved from the existing foundation during reconcile.

## project.yaml

This file records what discovery established about the target project.

| Area | What it records |
| --- | --- |
| `project` | Project name and an optional description. |
| `paths` | Detected manifest, source, test, and docs paths. |
| `discovery` | Status, confidence (`low`, `medium`, or `high`), and when discovery completed. |
| `verification.configured` | Whether verification checks are configured. |

Context documents such as architecture and constraints are separate Markdown files under `.loam/context/`. They start pending until someone investigates them. LOAM does not copy guesses from `project.yaml` into those documents as if they were confirmed design.

## Related documentation

- [Configuration Overview](./overview)
- [Project Discovery](../guides/project-discovery)
- [Init](../cli/init)
