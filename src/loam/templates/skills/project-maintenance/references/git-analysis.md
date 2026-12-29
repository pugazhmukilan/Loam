# Git Analysis Reference

Use git as the primary evidence source for what changed in a maintenance pass.

## Commands

Run from the project root and inspect output carefully:

```bash
git status --short
git diff --stat
git diff --name-status
git diff --name-only --cached
```

For changes relative to a base branch or commit:

```bash
git diff --name-status <base>...HEAD
git diff --stat <base>...HEAD
```

For untracked files listed by `git status --short` (lines starting with `??`), read them directly when relevant.

## Procedure

1. Determine the comparison baseline. Default to the working tree (staged plus unstaged) relative to `HEAD`; use the task or developer-provided base commit/branch when applicable.
2. Collect changed paths by category: source, tests, configuration, build/CI, documentation, dependencies, assets.
3. Read the actual diff for changed files that could affect behavior, architecture, interfaces, or documented facts. Do not infer impact from filenames alone.
4. Check for deletions and renames, which often leave stale links in documentation or feature maps.
5. Check dependency and lockfile changes; they may affect architecture, constraints, security notes, or verification.
6. Record limitations when Git is unavailable, the repository has no commits, or changes are outside the working tree.

## Output for Maintenance Report

- Baseline used (for example `working tree vs HEAD`, or base ref).
- Summarized changed paths by category.
- Candidate impacts identified, with evidence paths.
- Deleted or renamed paths that require documentation fixes.

See [maintenance validation](maintenance-validation.md) and [documentation rules](documentation-rules.md) for next steps.
