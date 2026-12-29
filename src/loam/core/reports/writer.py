from __future__ import annotations

from pathlib import Path
from typing import Any

from loam.core.clock import Clock
from loam.core.fs.safe_write import exclusive_write_text
from loam.core.markdown.frontmatter import dump_frontmatter


def render_document(meta: dict[str, Any], body: str) -> str:
    yaml_text = dump_frontmatter(meta, "\n")
    if not body.endswith("\n"):
        body += "\n"
    return f"---\n{yaml_text}---\n\n{body}"


def write_report(
    reports_dir: Path,
    prefix: str,
    clock: Clock,
    meta: dict[str, Any],
    body: str,
) -> Path:
    reports_dir.mkdir(parents=True, exist_ok=True)
    stamp = clock.compact()
    content = render_document(meta, body)
    counter = 1
    while True:
        suffix = "" if counter == 1 else f"-{counter}"
        path = reports_dir / f"{prefix}-{stamp}{suffix}.md"
        if exclusive_write_text(path, content):
            return path
        counter += 1


def latest_report(reports_dir: Path, prefix: str) -> Path | None:
    if not reports_dir.is_dir():
        return None
    matches = sorted(reports_dir.glob(f"{prefix}-*.md"))
    return matches[-1] if matches else None
