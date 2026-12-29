---
name: project-maintenance
version: "1.0.0"
description: Analyze changes after code work, identify genuinely affected features and documentation, apply approved updates, validate the foundation, and write a maintenance report.
---

# Project Maintenance

## Purpose

Keep the LOAM foundation accurate after code changes without unnecessary churn. Maintenance reviews what actually changed, consults existing knowledge, updates only genuinely affected records, validates the result, and records what was done.

## When to Use

- After code changes in `implement-feature` or `fix-bug` workflows.
- Before completing a task when behavior, architecture, or documentation may have changed.
- When the developer requests a foundation review after a set of changes.

## Inputs and Preconditions

- Git repository with working tree changes, or an explicit description of changed files.
- Current context documents, feature maps, task records, and ADR records.
- Access to `loam check` and the project's configured checks.

## Procedure

1. **Analyze the change.** Follow [git analysis](references/git-analysis.md) to determine baseline, changed files, and intent. If Git is unavailable, use the developer's change description and record the limitation.
2. **Map impact.** Identify affected features, components, entry points, and documentation using [feature map rules](references/feature-map-rules.md) and [architecture update rules](references/architecture-update-rules.md). Consult existing feature maps, [architecture](../../../.loam/context/architecture.md), decisions, constraints, and glossary before concluding anything changed.
3. **Decide what genuinely needs updating.** For each candidate, decide update, no change, or needs developer input. Do not rewrite unrelated documents or restate code details already captured elsewhere.
4. **Apply updates within approval rules.** Make targeted edits following [documentation rules](references/documentation-rules.md) and the documentation-maintenance skill. Ask before destructive edits, architecture changes, dependency additions, or removing documented knowledge. Record durable decisions as ADRs.
5. **Update maintenance records.** Append a concise entry to [maintenance log](../../../.loam/documentation/maintenance-log.md) only when real maintenance changes were made. Add user-visible changes to [changelog](../../../.loam/documentation/changelog.md) when appropriate.
6. **Validate.** Follow [maintenance validation](references/maintenance-validation.md): run `loam check`, run applicable verification when code changed, and confirm links, feature index consistency, and truthful statuses.
7. **Write the maintenance report.** Use the [maintenance report template](templates/maintenance-report.md) and save the completed report under `{{ foundation.root }}/reports/maintenance/` with a date-stamped filename. Summarize changed, unchanged, skipped, and unresolved items.

## References

- [Git analysis](references/git-analysis.md)
- [Documentation rules](references/documentation-rules.md)
- [Feature map rules](references/feature-map-rules.md)
- [Architecture update rules](references/architecture-update-rules.md)
- [Maintenance validation](references/maintenance-validation.md)
- [Maintenance report template](templates/maintenance-report.md)
- [Engineering principles](../../../.loam/instructions/engineering-principles.md)
- [Documentation rules (instruction)](../../../.loam/instructions/documentation-rules.md)
- [Feature index](../../../.loam/features/feature-index.md)
- [Maintenance log](../../../.loam/documentation/maintenance-log.md)

## Completion Criteria

- Change scope and affected features identified with evidence.
- Only genuinely affected documentation, feature maps, and records are updated.
- Durable decisions recorded and approvals obtained where required.
- `loam check` and applicable verification results are reported honestly.
- Maintenance report written to `{{ foundation.root }}/reports/maintenance/` and maintenance log updated only for real maintenance work.
