from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from typer.testing import CliRunner

from loam.cli import app

runner = CliRunner()


@pytest.fixture
def project(tmp_path: Path) -> Path:
    return tmp_path


@pytest.fixture
def initialized(project: Path) -> Path:
    result = invoke(project, "init")
    assert result.exit_code == 0, result.output
    return project


def invoke(project: Path, *args: str) -> Any:
    return runner.invoke(app, ["--cwd", str(project), *args])


def invoke_json(project: Path, *args: str) -> tuple[int, dict[str, Any]]:
    result = invoke(project, *args, "--json")
    payload = json.loads(result.stdout)
    return result.exit_code, payload
