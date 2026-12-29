from __future__ import annotations

import re

_FENCE_RE = re.compile(r"^\s*(```|~~~)")
_MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
_INLINE_CODE_RE = re.compile(r"`([^`\n]+)`")

_EXTERNAL_PREFIXES = ("http://", "https://", "mailto:", "#")


def strip_code_fences(text: str) -> str:
    output: list[str] = []
    fence: str | None = None
    for line in text.splitlines():
        match = _FENCE_RE.match(line)
        if match:
            marker = match.group(1)
            if fence is None:
                fence = marker
            elif marker == fence:
                fence = None
            continue
        if fence is None:
            output.append(line)
    return "\n".join(output)


def extract_markdown_links(text: str) -> list[str]:
    cleaned = strip_code_fences(text)
    targets: list[str] = []
    for match in _MD_LINK_RE.finditer(cleaned):
        raw = match.group(1).strip()
        if not raw:
            continue
        target = raw[1 : raw.index(">")] if raw.startswith("<") and ">" in raw else raw.split()[0]
        target = target.strip()
        if not target or target.startswith(_EXTERNAL_PREFIXES):
            continue
        targets.append(target)
    return targets


def extract_inline_code_paths(text: str) -> list[str]:
    cleaned = strip_code_fences(text)
    paths: list[str] = []
    for match in _INLINE_CODE_RE.finditer(cleaned):
        token = match.group(1).strip()
        if not token.startswith((".loam/", ".agents/", ".claude/")):
            continue
        if any(marker in token for marker in ("<", ">", "*", "{{", "YYYY")):
            continue
        token = token.split("#", 1)[0].rstrip(".,;:)")
        if token:
            paths.append(token)
    return paths


def extract_reference_paths(text: str) -> list[str]:
    return [*extract_markdown_links(text), *extract_inline_code_paths(text)]
