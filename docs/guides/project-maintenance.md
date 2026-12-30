---
title: Project Maintenance
description: Keep a LOAM foundation healthy after the initial setup.
---

# Project Maintenance

Initialization is the start. The foundation stays useful when tasks, context, skills, and checks move together.

## A maintenance pass

```bash
loam status
loam check
loam sync --check
loam task list --status active,blocked
```

Start with `status` for attention items and the suggested next command. Run `check` after edits to instructions, tasks, features, workflows, or skills. Run `sync --check` when skill roots may have drifted. A writing `loam sync` is a separate, intentional step.

## Safe edits

- Add project facts in `.loam/context/` and decisions in `.loam/context/decisions/`.
- Change task status with `loam task update`, not by dragging files between folders.
- Re-run `loam init` if foundation files were deleted. Matching files are left alone. Conflicts are reported.
- Update managed blocks by letting `init` or `sync` rewrite the region between `<!-- loam:begin -->` and `<!-- loam:end -->`.
- Put project changelog notes in `.loam/documentation/`, which belongs to the target project. This documentation website reads the `docs/` directory of the LOAM repository, not `.loam/documentation/` inside an unrelated project.

## When check fails

`loam check` prints issue codes and paths and writes `.loam/reports/validation/`. Fix the reported files and run `check` again. A passing run can still print warnings. Exit code `1` means there are failures.

## When skills conflict

If both `.agents/skills/` and `.claude/skills/` changed the same skill, `loam sync` will not pick a winner. Read the conflict, then either edit one side so the other can copy, or run `loam sync --prefer agents` or `loam sync --prefer claude` after that review.

## Related documentation

- [Status](../cli/status)
- [Check](../cli/check)
- [Sync](../cli/sync)
- [Architecture](../concepts/architecture)
