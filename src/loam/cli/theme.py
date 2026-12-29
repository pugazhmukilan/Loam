from __future__ import annotations

from rich.console import Console
from rich.theme import Theme

from loam.cli.ui import ACCENT, ACCENT_LIGHT, build_theme
from loam.cli.ui import make_console as _ui_make_console

LOAM_PRIMARY = ACCENT
LOAM_PRIMARY_LIGHT = ACCENT_LIGHT
LOAM_INFO = ACCENT_LIGHT
LOAM_SUCCESS = "#5FD38A"
LOAM_WARNING = "#E5C04B"
LOAM_ERROR = "#F0646E"
LOAM_THEME: Theme = build_theme(light=False)


def make_console(*, stderr: bool = False, soft_wrap: bool = False) -> Console:
    del soft_wrap
    return _ui_make_console(stderr=stderr)
