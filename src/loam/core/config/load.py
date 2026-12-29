from __future__ import annotations

from pathlib import Path
from typing import Any, TypeVar

import yaml
from pydantic import BaseModel, ValidationError

from loam.core import layout, paths
from loam.core.config.schema import ChecksConfig, FoundationConfig, ProjectConfig
from loam.core.errors import LoamError

M = TypeVar("M", bound=BaseModel)


def read_text_exact(path: Path) -> str:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return handle.read()


def parse_yaml_text(text: str, *, path: str) -> Any:
    try:
        return yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise LoamError(
            "CONFIG_PARSE_ERROR",
            f"Could not parse YAML in {path}: {exc}",
            hint=f"Fix the YAML syntax in {path}.",
        ) from exc


def load_yaml_dict(path: Path, rel_label: str | None = None) -> dict[str, Any]:
    label = rel_label or str(path)
    if not path.is_file():
        raise LoamError(
            "CONFIG_MISSING",
            f"Configuration file not found: {label}",
            hint="Run `loam init` to create the foundation.",
        )
    text = read_text_exact(path)
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise LoamError(
            "CONFIG_PARSE_ERROR",
            f"Could not parse YAML in {label}: {exc}",
            hint=f"Fix the YAML syntax in {label}.",
        ) from exc
    if not isinstance(data, dict):
        raise LoamError(
            "CONFIG_INVALID",
            f"Configuration file {label} must contain a YAML mapping.",
            hint=f"Fix the structure of {label}.",
        )
    return data


def validate_model(model_type: type[M], data: dict[str, Any], *, label: str) -> M:
    try:
        return model_type.model_validate(data)
    except ValidationError as exc:
        raise LoamError(
            "CONFIG_INVALID",
            f"Invalid configuration in {label}: {exc.errors()[0].get('msg', str(exc))}",
            hint=f"Fix the schema errors in {label}.",
        ) from exc


def load_foundation(root: Path) -> FoundationConfig:
    path = paths.foundation_file(root)
    return validate_model(FoundationConfig, load_yaml_dict(path), label=layout.FOUNDATION_FILE)


def load_project(root: Path) -> ProjectConfig:
    path = paths.loam_dir(root) / layout.PROJECT_FILE
    return validate_model(ProjectConfig, load_yaml_dict(path), label=layout.PROJECT_FILE)


def load_checks(root: Path) -> ChecksConfig:
    path = paths.loam_dir(root) / layout.CHECKS_FILE
    return validate_model(ChecksConfig, load_yaml_dict(path), label=layout.CHECKS_FILE)
