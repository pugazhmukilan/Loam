from __future__ import annotations

import re
from collections.abc import Iterable
from pathlib import Path
from urllib.parse import unquote

from loam.core.check.types import Finding
from loam.core.fs.safe_write import read_text_exact
from loam.core.markdown.links import extract_inline_code_paths, extract_markdown_links
from loam.core.paths import is_within

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_OPTIONAL_SKILL_ROOTS = {".agents/skills", ".claude/skills", ".agents", ".claude"}


def rel(root: Path, path: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def finding(
    category: str,
    severity: str,
    code: str,
    message: str,
    *,
    path: str | None = None,
    hint: str | None = None,
) -> Finding:
    return Finding(
        category=category,
        severity=severity,  # type: ignore[arg-type]
        code=code,
        message=message,
        path=path,
        hint=hint,
    )


def is_date(value: object) -> bool:
    if hasattr(value, "isoformat"):
        return True
    text = str(value or "").strip()
    return bool(_DATE_RE.match(text))


def resolve_reference(root: Path, source_file: Path, target: str) -> Path | None:
    raw = target.strip()
    if not raw:
        return None
    if raw.startswith(("http://", "https://", "mailto:", "#")):
        return None
    raw = raw.split("#", 1)[0].strip()
    if not raw:
        return None
    raw = unquote(raw)
    if raw.startswith("/"):
        candidate = root / raw.lstrip("/")
    elif raw.startswith((".loam/", ".agents/", ".claude/")):
        candidate = root / raw
    else:
        candidate = source_file.parent / raw
    return candidate


def check_references(
    root: Path,
    source_file: Path,
    text: str,
    category: str,
) -> list[Finding]:
    findings: list[Finding] = []
    seen: set[str] = set()
    markdown_targets = extract_markdown_links(text)
    inline_targets = extract_inline_code_paths(text)
    for kind, targets in (("markdown", markdown_targets), ("inline", inline_targets)):
        for target in targets:
            key = f"{kind}:{target}"
            if key in seen:
                continue
            seen.add(key)
            resolved = resolve_reference(root, source_file, target)
            if resolved is None:
                continue
            if not is_within(root, resolved):
                findings.append(
                    finding(
                        category,
                        "warning",
                        "REFERENCE_OUTSIDE_ROOT",
                        f"Reference points outside the project root: {target}",
                        path=rel(root, source_file),
                        hint="Use project-relative paths in foundation documents.",
                    )
                )
                continue
            if not resolved.exists():
                normalized = target.split("#", 1)[0].strip().rstrip("/")
                if normalized in _OPTIONAL_SKILL_ROOTS:
                    continue
                findings.append(
                    finding(
                        category,
                        "error",
                        "REFERENCE_BROKEN",
                        f"Broken reference: {target}",
                        path=rel(root, source_file),
                        hint=f"Create the referenced path or fix the link (resolved to {rel(root, resolved)}).",
                    )
                )
    return findings


def check_relative_links(
    root: Path,
    source_file: Path,
    text: str,
    category: str,
    *,
    code: str = "BROKEN_LINK",
) -> list[Finding]:
    findings: list[Finding] = []
    seen: set[str] = set()
    for target in extract_markdown_links(text):
        cleaned = target.split("#", 1)[0].strip()
        if not cleaned or cleaned in seen:
            continue
        seen.add(cleaned)
        if cleaned.startswith("/"):
            continue
        cleaned = unquote(cleaned)
        candidate = (source_file.parent / cleaned).resolve()
        if not is_within(root, candidate):
            continue
        if not candidate.exists():
            findings.append(
                finding(
                    category,
                    "error",
                    code,
                    f"Broken relative link in {rel(root, source_file)}: {target}",
                    path=rel(root, source_file),
                    hint=f"Create {rel(root, candidate)} or fix the link target.",
                )
            )
    return findings


def read_if_file(path: Path) -> str | None:
    if path.is_file():
        return read_text_exact(path)
    return None


def iter_markdown_files(directory: Path) -> Iterable[Path]:
    if not directory.is_dir():
        return []
    return [
        path
        for path in sorted(directory.rglob("*.md"))
        if path.is_file()
        and not path.name.startswith(("_", "."))
        and not any(part.startswith(".") for part in path.relative_to(directory).parts)
    ]
