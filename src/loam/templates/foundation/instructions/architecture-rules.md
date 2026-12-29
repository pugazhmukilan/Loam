# Architecture Rules

## Consult Before Changing Structure

Read the documented architecture in [architecture context](../context/architecture.md) and relevant decision records under [decision templates](../context/decisions/_template.md) before adding components, moving boundaries, or introducing new dependencies.

## Respect Existing Boundaries

Keep responsibilities within their documented modules. Do not bypass public interfaces to reach into internal implementation details. When a boundary is unclear, mark it as an open question and ask.

## No Unapproved Architectural Change

Architectural changes require explicit developer approval and a task that explains motivation, alternatives, and trade-offs. Small implementation choices that stay inside documented boundaries do not require a formal decision record.

## Record Durable Decisions

When a decision affects future work, record it as a numbered ADR in `{{ foundation.root }}/context/decisions/` using the ADR template, and link it from [architecture context](../context/architecture.md). Keep one decision per record.

## Keep Constraints Honest

Project-specific limits belong in [project constraints](../context/constraints.md), not in these generic rules. Update both only with evidence.
