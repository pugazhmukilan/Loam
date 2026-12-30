---
title: Overview
description: Where LOAM stores project configuration and which files are safe to edit.
---

# Configuration Overview

LOAM keeps configuration in the target project, under `.loam/config/` and `.loam/verification/`. There is no user account, remote config service, or global hidden state.

| File | Purpose |
| --- | --- |
| `.loam/config/foundation.yaml` | Managed foundation metadata, enabled agents, modules, id settings, and asset records. |
| `.loam/config/project.yaml` | Discovered project name, paths, discovery status, and whether verification is configured. |
| `.loam/verification/checks.yaml` | The checks `loam verify` can run. |
| `.loam/verification/strategy.md` | The project's verification strategy notes. |

`foundation.yaml` is managed by LOAM. Prefer commands (`init`, `task`, `sync`) over hand-editing hashes, asset records, or entrypoint lists. `project.yaml` records discovery results and can be corrected when a detected path is wrong. Day-to-day project knowledge belongs in `.loam/context/` and `.loam/instructions/`, not in the YAML ids.

Global CLI flags such as `--cwd` and `--json` are invocation options. They are not stored in these files.

## Related documentation

- [Project Config](./project-config)
- [Verification Checks](./verification-checks)
- [Architecture](../concepts/architecture)
