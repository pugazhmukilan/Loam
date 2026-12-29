---
report: verify
generatedAt: "YYYY-MM-DDTHH:MM:SSZ"
result: passed | failed
scope: all | changed | task
task: TASK-NNN
counts:
  executed: 0
  passed: 0
  failed: 0
  skipped: 0
checks: []
---

# Verification Report Template

Use this structure when summarizing verification in a handoff or review when a full report is needed outside `loam verify`. `loam verify` generates its own report files automatically.

## Scope

- Command:
- Task or changed files:
- Base ref (if any):

## Results

| Check | Level | Result | Exit code | Duration |
| --- | --- | --- | --- | --- |
| _Example_ | linting | passed | 0 | 1.2s |

## Summary

- Executed:
- Passed:
- Failed:
- Skipped:
- Overall result:

## Failure Details

Include failing check ids, exit codes, timeouts, and short output excerpts.

## Unverified Areas

List checks that could not run and behavior not covered.

## References

- [Verification strategy](../../../../.loam/verification/strategy.md)
- [Verification rules](../../../../.loam/instructions/verification-rules.md)
- [Evidence guide](../references/evidence-guide.md)
