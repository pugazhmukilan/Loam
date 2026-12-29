from __future__ import annotations

import re
from pathlib import Path

from loam.core import layout
from loam.core.check.types import CheckContext, Finding
from loam.core.check.validators.common import check_relative_links, finding, read_if_file, rel
from loam.core.errors import FrontmatterError
from loam.core.fs.safe_write import read_text_exact
from loam.core.markdown.frontmatter import parse_document
from loam.core.markdown.links import extract_markdown_links, strip_code_fences
from loam.core.paths import foundation_path

CATEGORY = "documentation"
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")


def _heading_title(path: Path, text: str) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped[2:].strip()
    return path.stem.replace("-", " ").title()


def _doc_files(root: Path) -> list[Path]:
    loam = foundation_path(root, ".")
    if not loam.is_dir():
        return []
    excluded_dirs = {
        layout.INSTRUCTIONS_DIR,
        layout.WORKFLOWS_DIR,
        "reports",
    }
    paths: list[Path] = []
    for path in sorted(loam.rglob("*.md")):
        if not path.is_file() or path.name.startswith((".", "_")):
            continue
        relative = path.relative_to(loam)
        if any(part in excluded_dirs for part in relative.parts[:-1]):
            continue
        paths.append(path)
    return paths


def validate(ctx: CheckContext) -> list[Finding]:
    root = ctx.root
    findings: list[Finding] = []

    context_dir = foundation_path(root, layout.CONTEXT_DIR)
    for path in sorted(context_dir.glob("*.md")) if context_dir.is_dir() else []:
        if not path.is_file() or path.name.startswith(("_", ".")):
            continue
        rel_path = rel(root, path)
        text = read_if_file(path) or ""
        try:
            doc = parse_document(text)
        except FrontmatterError as exc:
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "DOC_FRONTMATTER_INVALID",
                    f"Invalid context document frontmatter in {rel_path}: {exc}",
                    path=rel_path,
                    hint="Fix the YAML frontmatter.",
                )
            )
            continue
        status = str(doc.meta.get("status", "")).strip()
        if status == "pending":
            foundation_rel = path.relative_to(foundation_path(root, ".")).as_posix()
            title = _heading_title(path, text)
            findings.append(
                finding(
                    CATEGORY,
                    "warning",
                    "DISCOVERY_PENDING",
                    f"{title} documentation is pending ({foundation_rel})",
                    path=rel_path,
                    hint=f"Investigate and complete {title.lower()} documentation, then update its status.",
                )
            )
        elif status and status not in layout.CONTEXT_STATUSES:
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "DOC_FRONTMATTER_INVALID",
                    f"Invalid context status `{status}` in {rel_path}.",
                    path=rel_path,
                    hint="Use status: pending, partial, or complete.",
                )
            )

    for path in _doc_files(root):
        text = read_if_file(path) or ""
        findings.extend(
            check_relative_links(
                root,
                path,
                text,
                CATEGORY,
                code="DOC_BROKEN_LINK",
            )
        )

    index_path = foundation_path(root, layout.DOCUMENTATION_INDEX)
    if index_path.is_file():
        text = read_text_exact(index_path)
        seen: set[str] = set()
        for target in extract_markdown_links(text):
            cleaned = target.split("#", 1)[0].strip()
            if not cleaned or cleaned.startswith("/") or cleaned in seen:
                continue
            seen.add(cleaned)
            candidate = (index_path.parent / cleaned).resolve()
            if not candidate.exists():
                findings.append(
                    finding(
                        CATEGORY,
                        "error",
                        "DOC_INDEX_MISSING",
                        f"documentation-index.md references a missing file: {target}",
                        path=rel(root, index_path),
                        hint="Fix the reference or restore the missing document.",
                    )
                )

    heading_sources: dict[str, str] = {}
    emitted: set[tuple[str, str]] = set()
    docs: list[Path] = []
    instructions_dir = foundation_path(root, layout.INSTRUCTIONS_DIR)
    if instructions_dir.is_dir():
        docs.extend(
            path
            for path in sorted(instructions_dir.glob("*.md"))
            if path.is_file() and not path.name.startswith(("_", "."))
        )
    if context_dir.is_dir():
        docs.extend(
            path
            for path in sorted(context_dir.glob("*.md"))
            if path.is_file() and not path.name.startswith(("_", "."))
        )
    for path in docs:
        text = read_if_file(path) or ""
        rel_path = rel(root, path)
        for line in strip_code_fences(text).splitlines():
            match = _HEADING_RE.match(line.strip())
            if not match:
                continue
            heading = " ".join(match.group(2).split())
            if not heading:
                continue
            first = heading_sources.get(heading)
            if first is None:
                heading_sources[heading] = rel_path
            elif first != rel_path and (heading, rel_path) not in emitted:
                emitted.add((heading, rel_path))
                findings.append(
                    finding(
                        CATEGORY,
                        "error",
                        "DOC_DUPLICATE_HEADING",
                        f'Duplicate heading "{heading}" appears in {first} and {rel_path}.',
                        path=rel_path,
                        hint="Keep section titles unique across instruction and context documents.",
                    )
                )
    return findings
