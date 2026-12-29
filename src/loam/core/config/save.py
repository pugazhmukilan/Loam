from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import BaseModel

from loam.core.config.schema import model_to_dict
from loam.core.fs.safe_write import atomic_write_text


def dump_yaml_model(model: BaseModel) -> str:
    data = model_to_dict(model)
    return str(yaml.safe_dump(data, sort_keys=False, allow_unicode=True))


def write_yaml_model(path: Path, model: BaseModel) -> None:
    atomic_write_text(path, dump_yaml_model(model))
