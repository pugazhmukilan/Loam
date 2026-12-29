# Architecture Update Rules Reference

Architecture documentation ([architecture.md](../../../../.loam/context/architecture.md)) records the verified structure of the system and links durable decisions. Keep it honest, concise, and slow to change.

## What Justifies an Update

Update architecture documentation only when verified evidence shows a change in:

- Major components or their responsibilities.
- Module or service boundaries and ownership.
- Data flow, persistence, or external integrations.
- Cross-cutting patterns that future work must follow.
- Constraints or quality attributes that shape structure.

Ordinary implementation details, file moves within a boundary, and local refactoring do not require architecture updates.

## Procedure

1. Gather evidence from changed code, configuration, and tests. Distinguish observed structure from intended design.
2. Check existing [architecture](../../../../.loam/context/architecture.md), [constraints](../../../../.loam/context/constraints.md), and decision records. If the change contradicts a documented decision, stop and ask the developer.
3. Update only affected sections and add source references. Update `status`, `confidence`, `updated`, and `sources` in frontmatter.
4. If the change introduces or changes a durable decision, create a numbered ADR from [the ADR template](../../../../.loam/context/decisions/_template.md), link it from architecture, and mark superseded decisions clearly. Get developer approval before accepting architectural changes.
5. Do not duplicate architecture descriptions in feature maps, instructions, or changelog. Link instead.
6. If impact cannot be verified, record an open question or `needs-update`/pending status; do not speculate.

## Approval Boundary

The maintenance pass may update architecture text to match an already-approved change. It must not declare a new architectural direction, boundary change, dependency adoption, or replacement of a decision without explicit developer approval.

## Validation

Run `loam check` after edits to confirm links resolve and context metadata is valid. Report unresolved questions in the maintenance report.
