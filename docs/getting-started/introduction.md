---
title: Introduction
description: What LOAM is, the problem it solves, and how the local foundation fits together.
---

# Introduction

LOAM is a local, deterministic CLI for agent-driven software development. It installs and maintains a shared workspace inside a repository so coding agents start from the same instructions, context, tasks, workflows, verification checks, and skills.

LOAM does not call a language model, contact a network service, or keep a hidden database. The repository holds the state as readable Markdown, YAML, and thin agent entry files.

## The problem

AI coding agents are capable, but each session often starts without shared project memory. Teams repeat the same guidance in several instruction files, lose decisions between sessions, and accept "tests passed" without a durable record of what actually ran.

| Problem | How LOAM helps |
| --- | --- |
| Agents rediscover the project every session. | Seeds a structured `.loam/` workspace with context, instructions, state, and workflows. |
| Each agent tool wants its own instructions and skills. | Writes thin entry files and keeps shared skills aligned between skill roots. |
| Guidance drifts between documents. | Keeps one canonical foundation and validates it with `loam check`. |
| Work is vague or forgotten. | Tracks Markdown tasks through a real lifecycle with priorities, feature links, and a completion evidence guard. |
| Claims of success are not backed by evidence. | `loam verify` runs configured checks and records commands, exit codes, timing, and output. |
| Existing files get overwritten. | `init` can preview a plan, report conflicts, and preserve existing content. |

## What a session looks like

1. `loam init` creates `.loam/` and connects the enabled agent entry points.
2. `loam status` shows foundation health, discovery state, task counts, and a suggested next command.
3. `loam task` turns planned work into tracked Markdown tasks.
4. `loam verify` runs configured checks and records evidence.
5. `loam check` validates the foundation itself.
6. `loam sync` mirrors skills between agent skill roots and refreshes managed entry blocks.

Coding agents are expected to read `AGENTS.md` first, follow the workflow or skill for the current activity, update task state, and never claim verification that did not happen.

## Where to go next

- [Installation](./installation) covers installing from PyPI and working from a source checkout.
- [Quick Start](./quick-start) initializes a repository and walks through the first task.
- [Architecture](../concepts/architecture) maps the foundation layout.
- [CLI Overview](../cli/overview) lists commands, global options, and exit codes.
