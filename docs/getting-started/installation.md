---
title: Installation
description: Install the LOAM CLI from a source checkout with uv or pip.
---

# Installation

LOAM requires Python 3.11 or newer. Git is optional. When Git is available, LOAM can detect the repository and `loam verify --changed` can select checks from changed files.

The CLI and this documentation website are separate. Installing LOAM does not install or run the website.

## From a source checkout with uv

```bash
uv sync
uv run loam --version
```

`uv sync` creates the project environment and installs the CLI plus development tools used by the test suite.

## With pip

```bash
pip install -e .
loam --version
```

An editable install exposes the `loam` command in the current Python environment.

## Choose a project directory

By default, LOAM uses the current working directory. Pass `--cwd` before the command to target another project:

```bash
loam --cwd /path/to/project status
```

`--cwd` is a global option. It belongs before the command name, not after it.

## Confirm the install

```bash
loam --help
loam --version
```

The version reported for this repository line is `0.1.0`.

## Related documentation

- [Quick Start](./quick-start)
- [Development Setup](../development/development-setup)
- [CLI Overview](../cli/overview)
