from __future__ import annotations

from importlib import resources
from importlib.resources.abc import Traversable
from pathlib import Path

import yaml
from pydantic import BaseModel, Field, ValidationError

from loam.core.errors import LoamError


class AssetSpec(BaseModel):
    id: str
    source: str
    target: str
    root: str
    category: str
    strategy: str
    editPolicy: str
    required: bool = True
    module: str


class TemplateManifest(BaseModel):
    schemaVersion: int = 1
    assets: list[AssetSpec] = Field(default_factory=list)
    directories: list[str] = Field(default_factory=list)
    gitkeep: list[str] = Field(default_factory=list)


def templates_traversable() -> Traversable:
    return resources.files("loam").joinpath("templates")


def packaged_templates_dir() -> Path:
    return Path(str(templates_traversable()))


def load_manifest_text(text: str) -> TemplateManifest:
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise LoamError("MANIFEST_INVALID", f"Could not parse template manifest: {exc}") from exc
    if not isinstance(data, dict):
        raise LoamError("MANIFEST_INVALID", "Template manifest must be a YAML mapping")
    try:
        return TemplateManifest.model_validate(data)
    except ValidationError as exc:
        raise LoamError("MANIFEST_INVALID", f"Invalid template manifest: {exc}") from exc


def load_manifest() -> TemplateManifest:
    manifest_path = templates_traversable().joinpath("manifest.yaml")
    return load_manifest_text(manifest_path.read_text(encoding="utf-8"))


def read_template(relative_source: str) -> str:
    parts = [part for part in relative_source.split("/") if part]
    return templates_traversable().joinpath(*parts).read_text(encoding="utf-8")


def list_skill_template_dirs() -> list[str]:
    skills_root = templates_traversable().joinpath("skills")
    names = [
        entry.name
        for entry in skills_root.iterdir()
        if entry.is_dir() and not entry.name.startswith((".", "_"))
    ]
    return sorted(names)


def list_skill_template_files(name: str) -> dict[str, bytes]:
    base = templates_traversable().joinpath("skills", name)
    files: dict[str, bytes] = {}

    def walk(node: Traversable, prefix: str) -> None:
        for child in sorted(node.iterdir(), key=lambda item: item.name):
            rel = f"{prefix}{child.name}"
            if child.is_dir():
                walk(child, f"{rel}/")
            else:
                files[rel] = child.read_bytes()

    walk(base, "")
    return files
