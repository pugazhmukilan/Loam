---
name: documentation-maintenance
version: "1.0.0"
description: Update feature maps, context documents, architecture notes, changelog, and documentation index after real changes without duplicating stale content.
---

# Documentation Maintenance

## Purpose

Keep project knowledge accurate with minimal, targeted edits. Documentation maintenance updates only what a change genuinely affects and preserves the single authoritative location for each fact.

## When to Use

- Behavior, entry points, components, architecture, conventions, or constraints changed.
- A feature map is marked `needs-update` or links to missing files.
- Before completing a task or ending a session with documentation impact.

## Inputs and Preconditions

- Description or diff of the change.
- Relevant feature maps, context documents, and task record.
- [Documentation rules](../../../.loam/instructions/documentation-rules.md) and [documentation index](../../../.loam/documentation/documentation-index.md).

## Procedure

1. **Identify affected resources.** From the diff and task, determine which feature maps, context files, ADRs, changelog, and state files are affected. Leave unaffected documents untouched.
2. **Update feature maps.** For changed feature behavior, entry points, components, or files, edit the matching map under `{{ foundation.root }}/features/maps/`. Keep `status` accurate (`draft`, `current`, `needs-update`, `deprecated`), update `updated`, and ensure listed paths exist. Use the [feature map template](../../../.loam/features/maps/_template.md) as the structure. Keep the [feature index](../../../.loam/features/feature-index.md) in sync with maps (ID, name, status, path).
3. **Update context documents.** Revise [project overview](../../../.loam/context/project-overview.md), [architecture](../../../.loam/context/architecture.md), [conventions](../../../.loam/context/conventions.md), [constraints](../../../.loam/context/constraints.md), or [glossary](../../../.loam/context/glossary.md) only with verified facts and sources. Update frontmatter `status`, `confidence`, `updated`, and `sources`.
4. **Record durable decisions.** Add a numbered ADR using the [ADR template](../../../.loam/context/decisions/_template.md) and link it from architecture.
5. **Update changelog for notable user-visible changes.** Follow the existing [changelog](../../../.loam/documentation/changelog.md) format; do not log trivial internal edits.
6. **Maintain links and uniqueness.** Use project-relative links that resolve. Keep section headings unique across instruction and context documents. Remove stale claims and broken links rather than appending contradictions.
7. **Validate.** Run `loam check` and fix documentation errors. Report any remaining warnings.

## References

- [Documentation rules](../../../.loam/instructions/documentation-rules.md)
- [Documentation index](../../../.loam/documentation/documentation-index.md)
- [Feature index](../../../.loam/features/feature-index.md)
- [Feature map template](../../../.loam/features/maps/_template.md)
- [Architecture](../../../.loam/context/architecture.md)
- [Changelog](../../../.loam/documentation/changelog.md)

## Completion Criteria

- Only genuinely affected documents changed.
- Feature index and maps are consistent and listed paths exist.
- Context claims have evidence; placeholders are removed where verified.
- Links resolve and headings remain unique.
- `loam check` result reported.
