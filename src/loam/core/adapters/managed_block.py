from __future__ import annotations

from loam.core import layout
from loam.core.errors import LoamError


def _newline_for(text: str) -> str:
    return "\r\n" if "\r\n" in text else "\n"


def _block_text(body: str, newline: str) -> str:
    normalized = body.replace("\r\n", "\n").strip("\n")
    normalized = normalized.replace("\n", newline)
    return f"{layout.MANAGED_BEGIN}{newline}{normalized}{newline}{layout.MANAGED_END}"


def _locate_block(text: str) -> tuple[int, int] | None:
    begin_count = text.count(layout.MANAGED_BEGIN)
    end_count = text.count(layout.MANAGED_END)
    if begin_count == 0 and end_count == 0:
        return None
    if begin_count != 1 or end_count != 1:
        raise LoamError(
            "MANAGED_BLOCK_INVALID",
            "File contains duplicate or unmatched LOAM managed-block markers.",
            hint="Keep exactly one <!-- loam:begin --> / <!-- loam:end --> pair and run again.",
        )
    begin = text.index(layout.MANAGED_BEGIN)
    end = text.index(layout.MANAGED_END)
    if end < begin:
        raise LoamError(
            "MANAGED_BLOCK_INVALID",
            "LOAM managed-block end marker appears before the begin marker.",
        )
    return begin, end + len(layout.MANAGED_END)


def has_block(text: str) -> bool:
    try:
        return _locate_block(text) is not None
    except LoamError:
        return False


def extract_block_body(text: str) -> str | None:
    located = _locate_block(text)
    if located is None:
        return None
    begin, end = located
    region = text[begin:end]
    body = region[len(layout.MANAGED_BEGIN) : -len(layout.MANAGED_END)]
    return body.strip()


def upsert_block(text: str, block_body: str) -> str:
    newline = _newline_for(text)
    block = _block_text(block_body, newline)
    located = _locate_block(text)
    if located is not None:
        begin, end = located
        return text[:begin] + block + text[end:]
    if not text:
        return block + "\n"
    base = text
    if not base.endswith(("\n", "\r\n")):
        base += newline
    if not base.endswith(newline + newline):
        base += newline
    return base + block + "\n"
