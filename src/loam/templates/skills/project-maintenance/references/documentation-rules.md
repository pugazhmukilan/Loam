# Documentation Rules for Maintenance

This reference guides maintenance edits. The authoritative instruction is [documentation-rules.md](../../../../.loam/instructions/documentation-rules.md); do not duplicate it elsewhere.

## Update If and Only If

- **Feature map:** behavior, entry points, components, files, or status of a feature actually changed.
- **Project overview:** verified project identity, purpose, structure, or repository conventions changed.
- **Architecture:** components, boundaries, data flows, integrations, or durable decisions changed and are verified.
- **Conventions:** observed tooling or coding conventions changed with evidence.
- **Constraints:** a verified limit, compatibility promise, or non-goal changed.
- **Glossary:** a domain term is added, renamed, or redefined with evidence.
- **ADR:** a durable architectural decision was made or superseded.
- **Changelog:** a notable user-visible change was made.
- **State and handoff:** active focus, blockers, next steps, or verification status changed.

## Style Rules

- State facts with sources; mark unverified statements as pending investigation.
- Use relative markdown links that resolve from the file containing them. Check relative depth before saving.
- Keep each fact in one authoritative file and link to it elsewhere.
- Do not append contradicting statements; replace stale content and note removals.
- Keep headings unique across instruction and context documents to avoid ambiguity.
- Never write secrets, tokens, or sensitive output into documentation.

## Preservation

- Do not rewrite unrelated sections, reorder documents, or perform formatting sweeps during maintenance.
- Preserve user-authored notes and history; update only the affected region.
- When unsure whether content is still accurate, leave it and ask the developer instead of guessing.

## Validation

After edits, run `loam check` and resolve errors. Documentation checks cover links, index references, duplicate headings, pending markers, and feature index consistency. See [maintenance validation](maintenance-validation.md).
