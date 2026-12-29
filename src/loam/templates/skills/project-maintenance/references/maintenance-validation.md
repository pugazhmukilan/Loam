# Maintenance Validation Reference

Validate foundation maintenance after edits and before reporting completion.

## Validation Steps

1. **Foundation check:** run `loam check`. Treat errors as blockers; review warnings (pending discovery documents, unconfigured verification, `needs-update` maps) and report them rather than hiding them.
2. **Link and index integrity:** confirm changed markdown links resolve and feature index entries match map files. `loam check` covers these; manually inspect any new path outside the foundation.
3. **Code verification:** if code changed alongside maintenance, run `loam verify` with the appropriate scope (`--task`, `--changed`, or all) and record results. Documentation-only maintenance normally does not require code checks, but state that reasoning.
4. **State consistency:** confirm task evidence, [current state](../../../../.loam/state/current-state.md), [active work](../../../../.loam/state/active-work.md), and handoffs match reality when touched.
5. **Approval records:** ensure any sensitive or architectural change had explicit developer approval and is documented.
6. **Maintenance log:** append an entry to [maintenance-log.md](../../../../.loam/documentation/maintenance-log.md) only when actual maintenance changes were made; format date, trigger, changes, verification, and report.

## Failure Handling

- Fix errors introduced by maintenance before finishing. If an error predates your changes, report it and avoid unrelated repair unless asked.
- Never suppress a failing check or mark a task completed to work around validation.
- If validation cannot run, record the reason and treat the maintenance as incomplete.

## Reporting

The completed [maintenance report](../templates/maintenance-report.md) must list:

- Validation commands and results.
- Remaining errors, warnings, and unresolved questions.
- Files changed and intentionally left unchanged.
- Follow-up work for the developer.

See [documentation rules](documentation-rules.md) and [feature map rules](feature-map-rules.md).
