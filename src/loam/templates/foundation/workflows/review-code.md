---
name: review-code
description: Review changed code against task criteria, standards, architecture, security, and tests.
whenToUse: Before merging, completing a task, or when the developer requests a code review.
skills:
  - code-review
inputs:
  - Diff, changed files, or pull request
  - Task acceptance criteria
outputs:
  - Prioritized review findings with file and line references
  - Explicit list of unverified areas
---

# Review Code

1. Identify the change scope using `git status`, `git diff`, and the relevant task (`loam task show <TASK-ID>`). If no task exists, ask what behavior the change should deliver.
2. Read the task's acceptance criteria and verification plan, plus relevant instruction files: [engineering principles](../instructions/engineering-principles.md), [coding standards](../instructions/coding-standards.md), [security standards](../instructions/security-standards.md), and [architecture rules](../instructions/architecture-rules.md).
3. Follow the `code-review` skill. Inspect the full changed files where needed, not only diff fragments, and check tests and documentation impact.
4. Classify findings by severity (`critical`, `high`, `medium`, `low`) with concrete file and line references and suggested fixes. Separate actual defects from questions and preferences.
5. Report what was not reviewed or verified. Do not claim checks ran unless they did.

## Completion Checklist

- [ ] Scope and acceptance criteria identified.
- [ ] Standards, architecture, security, and tests considered.
- [ ] Findings are specific, prioritized, and actionable.
- [ ] Review limitations stated.
