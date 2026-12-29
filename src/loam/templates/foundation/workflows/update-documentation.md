---
name: update-documentation
description: Update only the documentation genuinely affected by a change and validate the foundation.
whenToUse: When code or project behavior changed, or when documentation is known to be stale.
skills:
  - documentation-maintenance
  - project-maintenance
inputs:
  - Description or diff of the change
  - Current feature maps and context documents
outputs:
  - Updated feature maps, context, changelog, or ADRs as needed
  - Foundation validation result
---

# Update Documentation

1. Read [documentation rules](../instructions/documentation-rules.md) and the [documentation index](../documentation/documentation-index.md).
2. Identify the exact resources affected by the change. Consult the `project-maintenance` skill when the impact is not obvious from the diff.
3. Use the `documentation-maintenance` skill to update:
   - Feature maps for changed behavior, entry points, components, or files.
   - Context documents for verified changes to overview, architecture, conventions, constraints, or glossary.
   - An ADR for a durable architectural decision.
   - [changelog](../documentation/changelog.md) for user-visible changes, if the project uses it.
4. Keep one authoritative location per fact, use project-relative links, and remove stale statements instead of appending contradictions.
5. Validate with `loam check` and fix broken links, missing references, and duplicate section titles.

## Completion Checklist

- [ ] Affected resources identified; unaffected docs left alone.
- [ ] Updated claims are backed by evidence.
- [ ] Links resolve and headings remain unique.
- [ ] Changelog updated only for notable user-visible changes.
- [ ] `loam check` result reported.
