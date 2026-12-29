from __future__ import annotations

from loam.core.template.manifest import read_template, templates_traversable


def asset_exists(source: str) -> bool:
    parts = [part for part in source.split("/") if part]
    return templates_traversable().joinpath(*parts).is_file()


def load_asset_text(source: str) -> str:
    return read_template(source)
