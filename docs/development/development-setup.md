---
title: Development Setup
description: Set up a local environment for working on the LOAM CLI.
---

# Development Setup

The CLI is a Python package. The documentation website is a separate Node application. You can work on either one without installing the other, but a full repository checkout contains both.

## CLI

Requirements: Python 3.11 or newer, and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run loam --version
uv run pytest
uv run mypy src
uv run ruff check src tests
```

The environment includes Typer, Rich, Pydantic, PyYAML, and Questionary. Development tools are pytest, mypy, and ruff. mypy runs in strict mode against `src`. ruff checks `src` and `tests`.

Source layout:

| Path | Contents |
| --- | --- |
| `src/loam/cli/` | Commands, help, and terminal UI. |
| `src/loam/core/` | Init, discovery, tasks, validation, verification, and skill sync. |
| `src/loam/templates/` | Starter foundation files and skill templates. |
| `tests/` | CLI tests. |

Run the CLI against a sample directory with `uv run loam --cwd PATH init --dry-run` so you do not write a foundation into this repository by accident.

## Documentation website

The website has its own `package.json` and is not part of the Python package.

```bash
pnpm --dir website install
pnpm --dir website dev
```

See [Documentation Site](./documentation-site) for content rules and production build.

## Related documentation

- [Installation](../getting-started/installation)
- [Contributing](./contributing)
- [Documentation Site](./documentation-site)
