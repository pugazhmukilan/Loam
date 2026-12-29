from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import yaml

from loam.core.errors import FrontmatterError


@dataclass
class ParsedDocument:
    meta: dict[str, Any]
    body: str
    has_frontmatter: bool
    bom: bool
    newline: str


def _detect_newline(text: str) -> str:
    return "\r\n" if "\r\n" in text else "\n"


def parse_document(text: str) -> ParsedDocument:
    bom = text.startswith("\ufeff")
    content = text[1:] if bom else text
    newline = _detect_newline(content)
    lines = content.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        return ParsedDocument({}, content, False, bom, newline)
    closing: int | None = None
    for index in range(1, len(lines)):
        if lines[index].strip() in {"---", "..."}:
            closing = index
            break
    if closing is None:
        return ParsedDocument({}, content, False, bom, newline)
    raw_yaml = "".join(lines[1:closing])
    body = "".join(lines[closing + 1 :])
    try:
        loaded = yaml.safe_load(raw_yaml) if raw_yaml.strip() else {}
    except yaml.YAMLError as exc:
        raise FrontmatterError(f"Invalid YAML frontmatter: {exc}") from exc
    if loaded is None:
        loaded = {}
    if not isinstance(loaded, dict):
        raise FrontmatterError("Frontmatter must be a YAML mapping")
    meta: dict[str, Any] = {str(key): value for key, value in loaded.items()}
    return ParsedDocument(meta, body, True, bom, newline)


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    doc = parse_document(text)
    return doc.meta, doc.body


def dump_frontmatter(meta: dict[str, Any], newline: str = "\n") -> str:
    dumped = str(yaml.safe_dump(meta, sort_keys=False, allow_unicode=True))
    if newline != "\n":
        dumped = dumped.replace("\n", newline)
    if not dumped.endswith(newline):
        dumped += newline
    return dumped


def update_frontmatter(text: str, updates: dict[str, Any]) -> str:
    doc = parse_document(text)
    meta = dict(doc.meta)
    meta.update(updates)
    prefix = "\ufeff" if doc.bom else ""
    yaml_text = dump_frontmatter(meta, doc.newline)
    if doc.has_frontmatter:
        return (
            prefix
            + "---"
            + doc.newline
            + yaml_text
            + "---"
            + doc.newline
            + doc.body
        )
    return (
        prefix
        + "---"
        + doc.newline
        + yaml_text
        + "---"
        + doc.newline
        + doc.newline
        + doc.body
    )
