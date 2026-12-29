---
name: project-discovery
version: "1.0.0"
description: Systematically investigate a codebase and record verified project facts, evidence, unknowns, and open questions in LOAM context documents.
---

# Project Discovery

## Purpose

Build trustworthy project context from repository evidence instead of assumptions. Discovery records facts with sources and confidence, separates verified information from unknowns, and updates the context documents without inventing architecture, conventions, or constraints.

## When to Use

- The foundation's context documents are pending, stale, or contradicted by repository evidence.
- A new area of the codebase must be understood before planning or implementation.
- After significant structural changes, verify the [project overview](../../../.loam/context/project-overview.md), [architecture](../../../.loam/context/architecture.md), and [conventions](../../../.loam/context/conventions.md).

## Inputs and Preconditions

- Repository tree and relevant configuration, manifests, and documentation.
- Existing LOAM context files under `{{ foundation.root }}/context/`.
- Developer clarifications for facts that cannot be determined from files.

## Procedure

1. Define the scope of investigation and read existing context to avoid repeating verified facts. Treat current claims as unverified until confirmed.
2. Inventory evidence: manifests, build and CI configuration, tool configuration, entry points, tests, docs, and directory structure. Ignore generated and dependency directories.
3. For each relevant area, collect facts only from observed evidence. For every fact record the source path and confidence (`high`, `medium`, `low`). Clearly distinguish "file exists" from "project uses this approach".
4. Detect contradictions between files or between documentation and configuration. Report contradictions as open questions rather than choosing silently.
5. Identify unknowns that cannot be determined from structure, such as architecture rationale, domain model, runtime behavior, deployment topology, and testing strategy.
6. Update the appropriate context document:
   - [project overview](../../../.loam/context/project-overview.md): identity, purpose, and verified structural facts.
   - [architecture](../../../.loam/context/architecture.md): components, responsibilities, boundaries, data flows, and decision links.
   - [conventions](../../../.loam/context/conventions.md): observed tooling and coding conventions with evidence.
   - [constraints](../../../.loam/context/constraints.md): verified limits, compatibility, and non-goals.
   - [glossary](../../../.loam/context/glossary.md): verified domain terms.
7. Set document frontmatter `status` honestly (`pending`, `partial`, or `complete`), update `confidence`, `updated`, and `sources`. Remove placeholder rows only when real entries replace them.
8. List unresolved questions for the developer. Follow [documentation rules](../../../.loam/instructions/documentation-rules.md) for link style and single-source ownership.

## References

- [Project overview](../../../.loam/context/project-overview.md)
- [Architecture](../../../.loam/context/architecture.md)
- [Conventions](../../../.loam/context/conventions.md)
- [Constraints](../../../.loam/context/constraints.md)
- [Glossary](../../../.loam/context/glossary.md)
- [ADR template](../../../.loam/context/decisions/_template.md)
- [Engineering principles](../../../.loam/instructions/engineering-principles.md)

## Completion Criteria

- Updated context files contain only evidence-backed claims with sources and confidence.
- Unknowns and contradictions are listed explicitly as pending questions.
- Frontmatter statuses reflect reality: do not mark a document complete when areas remain unverified.
- No architecture, framework usage, or convention is inferred solely from a manifest name.
