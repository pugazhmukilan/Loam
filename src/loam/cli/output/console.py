from __future__ import annotations

from loam.cli.output.style import style_plain_output
from loam.cli.theme import make_console


def emit_human(text: str, *, stderr: bool = False) -> None:
    console = make_console(stderr=stderr, soft_wrap=True)
    console.print(style_plain_output(text))
