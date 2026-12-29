from __future__ import annotations

import re


def _newline(text: str) -> str:
    return "\r\n" if "\r\n" in text else "\n"


def _find_section(lines: list[str], heading: str) -> tuple[int, int] | None:
    heading_re = re.compile(rf"^##\s+{re.escape(heading)}\s*$")
    next_heading_re = re.compile(r"^#{1,2}\s+")
    start: int | None = None
    for index, line in enumerate(lines):
        if start is None:
            if heading_re.match(line.rstrip("\r\n")):
                start = index
        elif next_heading_re.match(line.rstrip("\r\n")):
            return start, index
    if start is not None:
        return start, len(lines)
    return None


def get_section(text: str, heading: str) -> str | None:
    lines = text.splitlines(keepends=True)
    found = _find_section(lines, heading)
    if found is None:
        return None
    start, end = found
    return "".join(lines[start + 1 : end])


def section_has_content(text: str, heading: str) -> bool:
    content = get_section(text, heading)
    if content is None:
        return False
    for raw in content.splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("<!--"):
            continue
        if set(stripped) <= {"-", " "}:
            continue
        return True
    return False


def append_to_section(text: str, heading: str, entry: str) -> str:
    nl = _newline(text)
    lines = text.splitlines(keepends=True)
    found = _find_section(lines, heading)
    if found is None:
        base = text
        if base and not base.endswith(("\n", "\r\n")):
            base += nl
        if base:
            base += nl
        return base + f"## {heading}{nl}{nl}{entry}{nl}"
    start, end = found
    insert_idx = end
    while insert_idx - 1 > start and lines[insert_idx - 1].strip() == "":
        insert_idx -= 1
    if insert_idx == start + 1:
        insertion = [f"{entry}{nl}"]
        if (
            start + 1 < len(lines)
            and lines[start + 1].strip() != ""
            and not lines[start + 1].lstrip().startswith("#")
        ):
            insertion.append(nl)
        lines[start + 1 : start + 1] = insertion
    else:
        if not lines[insert_idx - 1].endswith(("\n", "\r\n")):
            lines[insert_idx - 1] = lines[insert_idx - 1] + nl
        lines.insert(insert_idx, f"{entry}{nl}")
    return "".join(lines)
