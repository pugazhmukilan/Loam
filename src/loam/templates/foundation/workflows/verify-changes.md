---
name: verify-changes
description: Determine verification scope, run applicable checks, and record honest evidence.
whenToUse: After code, configuration, or documentation changes, or before completing a task.
skills:
  - testing
  - verification
inputs:
  - Task ID or description of changed files
outputs:
  - Verification report
  - Evidence linked from the task or summary
---

# Verify Changes

1. Read [verification rules](../instructions/verification-rules.md), [verification strategy](../verification/strategy.md), and the checks configured in `checks.yaml`.
2. Determine scope:
   - For a task with specific `checks`, run `loam verify --task <TASK-ID>`.
   - For a broad change, run `loam verify` or `loam verify --changed` (add `--base <ref>` when comparing against a branch or commit).
   - Use the `testing` skill to decide whether additional tests are needed beyond configured checks.
3. If no checks are configured, do not report success: use the `verification` skill's check setup to suggest relevant check kinds (including tests when project evidence exists) and ask the developer whether to add or enable checks, record the limitation if they decline, and note what manual evidence was gathered instead.
4. Run the verification and read the full result. Do not filter out failures.
5. Use the `verification` skill to record evidence in the task's Verification Evidence section and summarize executed, passed, failed, and skipped checks with the report path.
6. If checks fail, fix the cause or report the blocker; never weaken a check to make it pass.

## Completion Checklist

- [ ] Scope selection explained (all, task, changed, base).
- [ ] Verification report path recorded.
- [ ] Failures, errors, timeouts, and skipped checks reported honestly.
- [ ] Task evidence updated when a task is involved.
- [ ] Unverified areas clearly stated.
