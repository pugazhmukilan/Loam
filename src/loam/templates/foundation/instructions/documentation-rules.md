# Documentation Rules

## What to Update

Update only documentation affected by the change:

- Feature behavior or entry points: [feature index](../features/feature-index.md) and the matching feature map.
- Architecture, conventions, constraints, or terminology: the matching file under [context](../context/project-overview.md).
- Durable decisions: a numbered ADR under `{{ foundation.root }}/context/decisions/`.
- User-visible changes: [changelog](../documentation/changelog.md).
- Completed maintenance work: [maintenance log](../documentation/maintenance-log.md).
- Task status, progress, and evidence: the task file in `{{ foundation.root }}/tasks/`.

## Style and Linking

Write concise, evidence-backed statements. Prefer project-relative markdown links over duplicated explanations. Every fact should be traceable to a file, command, or decision.

## Avoid Duplication and Staleness

Each fact has one authoritative location (for example, conventions live in [project conventions](../context/conventions.md), not repeated in instructions). Replace stale claims instead of appending contradictions. Remove links to deleted files.

## Validation

After documentation changes, run `loam check` and fix broken links, missing references, and duplicate section titles.
