# Feature Map Rules Reference

Feature maps describe implemented product or system behavior and where it lives. They live at `{{ foundation.root }}/features/maps/FEAT-NNN.md` and are listed in the [feature index](../../../../.loam/features/feature-index.md).

## When to Update a Map

Update the relevant map when a change genuinely affects:

- User-visible or system behavior described in the map.
- Entry points or public interfaces.
- Components or repository paths implementing the feature.
- Dependencies, constraints, or verification approach.
- Feature status (draft, current, needs-update, deprecated).

Do not update a map for internal refactoring that leaves its described behavior, components, and paths accurate.

## Updating Safely

1. Open the matching map and the feature index row. Keep `id` and `name` consistent between both.
2. Edit only affected sections. Preserve unrelated behavior notes and history.
3. Update frontmatter `status`, `updated`, and optionally `components` and `files`. Every listed path must exist relative to the project root; remove or correct paths for deleted or moved files.
4. Keep markdown links project-relative and valid from the map's location (`../../context/...` reaches `.loam/context/`).
5. If behavior changed but the full impact is not yet understood, set `status: needs-update` and report what remains rather than writing speculative content. The foundation check surfaces a warning for this status.
6. Mark retired features `deprecated` (and explain what replaced them) rather than deleting history abruptly.

## Creating and Indexing a Map

- Copy [the map template](../../../../.loam/features/maps/_template.md) to `FEAT-NNN.md` using the next unused ID.
- Add a row to the feature index with ID, name, status, and link `maps/FEAT-NNN.md`. A missing map or index entry is a check error.
- Task documents can reference feature IDs in `features` frontmatter; ensure the ID exists.

## Relationships

- Feature maps describe "what and where"; [architecture](../../../../.loam/context/architecture.md) describes system structure; ADRs record why.
- Link related maps and ADRs sparingly instead of copying their content.
