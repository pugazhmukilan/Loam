# LOAM

Building the foundation for agent-driven software development.

LOAM is a technology-independent CLI that installs and maintains a structured
working environment for AI coding agents inside software projects.

## Status

Prototype implementation in progress. See `IMPLEMENTATION_PLAN.md` for the full
design and roadmap.

## Development

```text
uv sync
uv run loam --version
uv run pytest
uv run mypy src
uv run ruff check .
```

## Quick start (once implemented)

```text
cd my-project
loam init
loam status
loam check
```
