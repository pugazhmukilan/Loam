---
title: Harness Engineering
description: Why LOAM treats agent instructions, tasks, and verification as a project foundation.
---

# Harness Engineering

Harness engineering is the work of making a software project legible and verifiable for coding agents. The model can change. The project still needs stable instructions, visible work, and evidence that checks actually ran.

LOAM is that harness. It is technology-independent: it does not require a particular application framework. It looks for common Python, Node, Go, and Rust signals, records what it can support with evidence, and leaves unknowns marked as pending.

## Principles

- **One canonical foundation.** `.loam/` is the source of truth. `AGENTS.md` is the short entry that tells an agent what to read and which workflow or skill to use.
- **Thin adapters.** Claude, Codex, GitHub Copilot, and OpenCode get entry files and skill roots. Shared guidance stays in the foundation instead of being copied into four competing instruction trees.
- **Visible work.** Tasks are Markdown files with frontmatter. They have a status, a priority, and optional feature links.
- **Honest verification.** Configured checks run through `loam verify`. Results include failures, timeouts, and skipped checks.
- **Safe writes.** `init` and `sync` detect existing content and conflicts. `--dry-run` and `--check` preview work without writing.
- **Local and deterministic.** LOAM does not call models, contact remote services, or maintain a hidden database.

## What LOAM will not invent

Starter context files begin as pending investigation until the project fills them in. Discovery records manifests, conventional paths, and tooling signals it actually found. It does not fabricate an architecture, a domain model, or a deployment story.

## Related documentation

- [Core Concepts](./core-concepts)
- [Architecture](./architecture)
- [Project Discovery](../guides/project-discovery)
