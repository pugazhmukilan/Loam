# Handoff Protocol Reference

A handoff must let the next agent or developer resume work without reconstructing the session from memory.

## When to Write a Handoff

- Before ending a session with any unfinished task, blocker, or open decision.
- After a substantial change of focus or when leaving changes unverified.
- Skip a handoff for trivial completed work with no follow-up; state and task records suffice.

## Before Writing

1. Inspect `git status` and `git diff --stat` for actual changes.
2. Review `loam status`, active tasks, and any verification reports from the session.
3. Confirm what is verified, what failed, and what was not run.

## Required Content

- **Objective:** session goal and related task IDs.
- **Completed:** finished work with evidence or report paths.
- **In Progress:** modified files, current state, and the exact next step.
- **Blockers and Open Questions:** decisions needed from the developer and assumptions awaiting approval.
- **Verification Status:** commands/checks run, results, and unverified areas.
- **Recommended Next Steps:** ordered, concrete actions.

Use the project handoff template at `{{ foundation.root }}/state/handoffs/_template.md` and save as a dated file such as `YYYY-MM-DD-short-topic.md` in the same directory. Never overwrite prior handoffs.

## State Updates

- [Current state](../../../../.loam/state/current-state.md): update `phase`, `focus`, `blockers`, `nextAction`, and `updated` frontmatter, plus a short factual body.
- [Active work](../../../../.loam/state/active-work.md): list active and blocked task IDs with current status and next step; remove completed tasks.
- [Progress log](../../../../.loam/state/progress.md): append a dated line only for meaningful progress or decisions.
- Task files: append execution notes and truthful evidence; preserve history.

## Quality Rules

- Write facts, not optimism: failed or skipped checks must be visible.
- Keep it concise; link to tasks and reports instead of duplicating them.
- Do not include secrets, tokens, or sensitive command output.
- If work is complete, follow the [complete task workflow](../../../../.loam/workflows/complete-task.md) instead of leaving an open-ended handoff.
