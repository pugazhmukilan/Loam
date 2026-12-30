---
title: Project Discovery
description: What loam init records about a repository, and what it deliberately leaves pending.
---

# Project Discovery

Discovery runs as part of `loam init`. It is a local inspection of the target repository. It does not send source code anywhere and it does not ask a model to describe the project.

## What it looks for

LOAM checks for common ecosystem signals, including Python, Node, Go, and Rust manifests, plus a generic pass for repositories that do not match those detectors. It also notes conventional directories when they exist, such as `src`, `app`, `lib`, `packages`, `tests`, and `e2e`.

Tooling signals are recorded only when the marker file is present. Examples include formatter and linter configs, type-checker configs, and CI config files. Candidate verification commands can be suggested in the generated checks file. They stay inactive until you enable them.

Detected agent artifacts matter too. An existing `AGENTS.md`, `CLAUDE.md`, or Copilot instructions file is preserved or merged according to the `init` rules. It is not replaced silently.

## What it writes

Discovery updates `.loam/config/project.yaml` with the project name, path lists, discovery status, and confidence. The generated project overview in `.loam/context/` records identity, detected ecosystems, conventional paths, tooling signals, confidence, and pending areas, each tied to evidence when evidence exists.

These areas stay pending until a person or an agent investigates them:

- architecture
- domain model
- runtime behavior
- deployment
- testing strategy

Context statuses are `pending`, `partial`, and `complete`. Confidence is `low`, `medium`, or `high`.

## How to use the result

1. Run `loam init --dry-run` and read the discovery summary.
2. Run `loam init`.
3. Read `.loam/context/project-overview.md` and correct anything that was only a conventional guess.
4. Fill architecture, constraints, and decisions as you learn them. Do not mark an area complete without a source you can point to.
5. Enable the verification checks you actually want in `.loam/verification/checks.yaml`.

## Related documentation

- [Init](../cli/init)
- [Project Config](../configuration/project-config)
- [Harness Engineering](../concepts/harness-engineering)
