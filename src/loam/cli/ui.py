from __future__ import annotations

import os
import re
import shutil
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from rich.console import Console
from rich.text import Text
from rich.theme import Theme

from loam import TAGLINE, package_version
from loam.cli.help_text import HELP_OPTION_HELP
from loam.core.adapters.sync_run import SyncResult
from loam.core.check.types import CheckReport
from loam.core.discovery.types import DiscoveryResult
from loam.core.init.apply import InitResult
from loam.core.status.collect import StatusReport
from loam.core.tasks.store import TaskRecord
from loam.core.verify.runner import VerifyReport, failure_output_lines

ACCENT = "#BF40BF"
ACCENT_LIGHT = "#E29BE2"
TEXT = "#ECE8EE"
MUTED = "#B4AAB9"
RAIL = "#3F3440"
SUCCESS = "#5FD38A"
WARNING = "#E5C04B"
ERROR = "#F0646E"
ACCENT_SHADOW = "#7A2A7A"

LOAM_PRIMARY = ACCENT
LOAM_PRIMARY_LIGHT = ACCENT_LIGHT

BANNER_LINES = (
    "███      █████   █████  ██     ██",
    "██     ██   ██ ██   ██ ███   ███",
    "██     ██   ██ ██   ██ ████ ████",
    "██     ██   ██ ███████ ██ ███ ██",
    "██     ██   ██ ██   ██ ██     ██",
    "██     ██   ██ ██   ██ ██     ██",
    "███████  █████  ██   ██ ██     ██",
)
_BANNER_ASCII = "LOAM"

_UNICODE_PROBE = "◆◇●○│✓✗█▀▄·→"
_ASCII_MAP = {
    "◆": "*",
    "◇": "*",
    "●": "o",
    "○": "o",
    "│": "|",
    "✓": "+",
    "✗": "x",
    "█": "",
    "▀": "",
    "▄": "",
    "·": "-",
    "→": "->",
    "—": "-",
    "–": "-",
    "…": "...",
}

_SECTION_RE = re.compile(r"^\[loam\.section\](.+?)\[/\]$")


def _is_light_terminal() -> bool:
    override = os.environ.get("LOAM_LIGHT_TERMINAL", "").strip().lower()
    if override in {"1", "true", "yes"}:
        return True
    if override in {"0", "false", "no"}:
        return False
    colorfgbg = os.environ.get("COLORFGBG", "")
    if ";" in colorfgbg:
        try:
            background = int(colorfgbg.rsplit(";", 1)[1])
        except ValueError:
            return False
        return background >= 7
    return False


def build_theme(*, light: bool | None = None) -> Theme:
    light_terminal = _is_light_terminal() if light is None else light
    heading = "bold default" if light_terminal else f"bold {TEXT}"
    text = "default" if light_terminal else TEXT
    muted = "#5D5460" if light_terminal else MUTED
    accent_light = "#9E259E" if light_terminal else ACCENT_LIGHT
    rail = "#C9BFCB" if light_terminal else RAIL
    return Theme(
        {
            "loam.accent": f"bold {ACCENT}",
            "loam.accent.light": accent_light,
            "loam.accent.shadow": ACCENT_SHADOW,
            "loam.heading": heading,
            "loam.body": text,
            "loam.text": text,
            "loam.muted": muted,
            "loam.rail": rail,
            "loam.success": SUCCESS,
            "loam.warning": WARNING,
            "loam.error": ERROR,
            "loam.brand": f"bold {ACCENT}",
            "loam.title": f"bold {ACCENT}",
            "loam.section": heading,
            "loam.label": heading,
            "loam.accent.text": accent_light,
            "loam.command": heading,
            "loam.option": heading,
            "loam.argument": accent_light,
            "loam.path": accent_light,
            "loam.value": text,
            "loam.border": accent_light,
            "loam.example": accent_light,
            "loam.info": accent_light,
            "loam.usage": accent_light,
            "loam.pending": WARNING,
            "loam.passed": SUCCESS,
        }
    )


LOAM_THEME = build_theme(light=False)


def _stream_encoding(stream: Any) -> str | None:
    encoding = getattr(stream, "encoding", None)
    if isinstance(encoding, str) and encoding:
        return encoding
    stdout_encoding = getattr(sys.stdout, "encoding", None)
    return stdout_encoding if isinstance(stdout_encoding, str) else None


def _unicode_ok(stream: Any) -> bool:
    if os.environ.get("LOAM_ASCII", "").strip().lower() in {"1", "true", "yes"}:
        return False
    encoding = _stream_encoding(stream)
    if encoding is None:
        return True
    try:
        _UNICODE_PROBE.encode(encoding)
    except (UnicodeEncodeError, LookupError):
        return False
    return True


MAX_LAYOUT_WIDTH = 88


def terminal_width(stream: Any = None) -> int:
    columns = os.environ.get("COLUMNS", "").strip()
    if columns.isdigit():
        return max(20, min(int(columns), MAX_LAYOUT_WIDTH))
    try:
        size = shutil.get_terminal_size((80, 24))
        return max(20, min(size.columns, MAX_LAYOUT_WIDTH))
    except OSError:
        return 80


def make_console(
    *,
    stderr: bool = False,
    width: int | None = None,
    file: Any = None,
    force_terminal: bool | None = None,
) -> Console:
    stream = file if file is not None else (sys.stderr if stderr else sys.stdout)
    resolved_width = width or terminal_width(stream)
    no_color = bool(os.environ.get("NO_COLOR", ""))
    return Console(
        theme=build_theme(),
        file=stream,
        width=resolved_width,
        no_color=no_color,
        force_terminal=False if no_color else force_terminal,
        highlight=False,
        emoji=False,
        markup=False,
        soft_wrap=True,
    )


def can_prompt() -> bool:
    if os.environ.get("LOAM_NO_PROMPT", "").strip().lower() in {"1", "true", "yes"}:
        return False
    try:
        return bool(sys.stdin.isatty() and sys.stdout.isatty())
    except (AttributeError, OSError):
        return False


def _seg(text: str, style: str | None = None) -> Text:
    return Text(text, style=style or "")


def _assemble(*parts: tuple[str, str | None] | Text) -> Text:
    result = Text()
    for part in parts:
        if isinstance(part, Text):
            result.append_text(part)
        else:
            text, style = part
            result.append(text, style=style)
    return result


def _strip_markdown(line: str) -> str:
    value = line.rstrip()
    value = re.sub(r"^#{1,6}\s*", "", value)
    value = re.sub(r"\*\*(.+?)\*\*", r"\1", value)
    value = re.sub(r"`([^`]*)`", r"\1", value)
    value = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", value)
    value = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", value)
    value = re.sub(r"^\s*[-*]\s+\[[ xX]\]\s*", "○ ", value)
    return re.sub(r"^\s*[-*]\s+", "· ", value)


def _clean_markup(markup: str) -> str:
    return markup.replace("`", "")


class Rail:
    def __init__(
        self,
        *,
        console: Console | None = None,
        stderr: bool = False,
        width: int | None = None,
        ascii_mode: bool | None = None,
        stream: Any = None,
    ) -> None:
        self._stream = stream if stream is not None else (sys.stderr if stderr else sys.stdout)
        self._stderr = stderr
        self.width = width or (console.width if console is not None else terminal_width(self._stream))
        self.ascii = (not _unicode_ok(self._stream)) if ascii_mode is None else ascii_mode
        self.console = console or make_console(
            stderr=stderr, width=self.width, file=self._stream
        )
        self._has_output = False
        self._last_was_gap = True

    def glyph(self, char: str) -> str:
        if not self.ascii:
            return char
        return _ASCII_MAP.get(char, char)

    def text(self, value: str) -> str:
        if not self.ascii:
            return value
        return "".join(self.glyph(char) for char in value)

    def _print(self, line: Text) -> None:
        self.console.print(line, soft_wrap=True)
        self._has_output = True

    def _wrap_content(self, content: Text, available: int, next_available: int) -> list[Text]:
        if not content.plain:
            return [Text("")]
        first_chunks = list(content.wrap(self.console, max(1, available))) or [Text("")]
        if len(first_chunks) <= 1 or next_available >= available:
            return first_chunks
        first = first_chunks[0]
        remainder = content[len(first.plain) :]
        for _ in range(len(remainder.plain) - len(remainder.plain.lstrip(" "))):
            remainder = remainder[1:]
        if not remainder.plain:
            return [first]
        rest = list(remainder.wrap(self.console, max(1, next_available))) or [Text("")]
        return [first, *rest]

    def _print_prefixed(
        self, prefix: Text, content: Text, *, hanging: Text | None = None
    ) -> None:
        available = max(1, self.width - 4)
        hanging_width = len(hanging.plain) if hanging is not None else 0
        chunks = self._wrap_content(content, available, available - hanging_width)
        for index, chunk in enumerate(chunks):
            line = prefix.copy()
            if index and hanging is not None:
                line.append_text(hanging.copy())
            line.append_text(chunk)
            line.rstrip()
            self._print(line)

    def _node_prefix(self, char: str) -> Text:
        return _assemble((" ", None), (self.glyph(char), "loam.accent"), ("  ", None))

    def _rail_prefix(self) -> Text:
        return _assemble((" ", None), (self.glyph("│"), "loam.rail"), ("  ", None))

    def gap(self) -> None:
        self._print(_assemble((" ", None), (self.glyph("│"), "loam.rail")))
        self._last_was_gap = True

    def _ensure_gap(self) -> None:
        if self._has_output and not self._last_was_gap:
            self.gap()

    def start(self, command: str, context: str | None = None) -> None:
        content = Text(command, style="loam.accent")
        if context:
            content.append(self.text(" · "), style="loam.muted")
            content.append(self.text(context), style="loam.muted")
        self._print_prefixed(self._node_prefix("◆"), content)
        self._last_was_gap = False

    def start_text(self, content: Text) -> None:
        self._print_prefixed(self._node_prefix("◆"), content)
        self._last_was_gap = False

    def step(self, title: str) -> None:
        self._ensure_gap()
        content = Text(self.text(title), style="loam.heading")
        self._print_prefixed(self._node_prefix("●"), content)
        self._last_was_gap = False

    def line(
        self,
        content: str | Text,
        *,
        style: str | None = None,
        hanging: str = "",
    ) -> None:
        if isinstance(content, str):
            text = Text(self.text(content), style=style or "loam.text")
        else:
            text = content.copy()
            if style is not None:
                text.style = style
            elif text.style is None:
                text.style = "loam.text"
        lines = text.plain.split("\n")
        if len(lines) > 1:
            for index, part in enumerate(lines):
                if index:
                    self._last_was_gap = False
                self.line(part if part else Text(""), style=style, hanging=hanging)
            return
        hang = Text(self.text(hanging)) if hanging else None
        self._print_prefixed(self._rail_prefix(), text, hanging=hang)
        self._last_was_gap = False

    def columns(
        self,
        rows: Sequence[tuple[str | Text, str | Text]],
        *,
        label_style: str = "loam.heading",
        value_style: str = "loam.muted",
        gap: int = 2,
    ) -> None:
        if not rows:
            return
        if self.width < 80:
            for label, value in rows:
                label_text = (
                    Text(self.text(label), style=label_style)
                    if isinstance(label, str)
                    else label
                )
                value_text = (
                    Text(self.text(value), style=value_style)
                    if isinstance(value, str)
                    else value
                )
                self.line(label_text)
                if value_text.plain:
                    self.line(_assemble(("  ", None), value_text))
            return
        labels = [
            Text(self.text(label)) if isinstance(label, str) else label for label, _ in rows
        ]
        label_width = max(len(label.plain) for label in labels)
        for label, (_raw, value) in zip(labels, rows, strict=True):
            label_text = label.copy()
            label_text.style = label_style
            value_text = (
                Text(self.text(value), style=value_style)
                if isinstance(value, str)
                else value.copy()
            )
            if value_text.style is None:
                value_text.style = value_style
            padding = " " * (label_width - len(label.plain) + gap)
            row = _assemble(label_text, (padding, None), value_text)
            hanging = Text(" " * (label_width + gap))
            self._print_prefixed(self._rail_prefix(), row, hanging=hanging)
            self._last_was_gap = False

    def checklist(
        self,
        items: Sequence[tuple[str, str, str, str]],
        *,
        columns: int = 3,
    ) -> None:
        rendered: list[tuple[str, Text]] = []
        for marker, label, style, detail in items:
            label_text = self.text(label)
            detail_text = self.text(detail) if detail else ""
            text = _assemble(
                (self.glyph(marker), style),
                (" ", None),
                (label_text, "loam.text"),
            )
            if detail_text:
                text.append(" ")
                text.append(f"({detail_text})", style="loam.muted")
            visible = label_text + (f" ({detail_text})" if detail_text else "")
            rendered.append((visible, text))
        if self.width < 80 or columns <= 1:
            for _label, text in rendered:
                self.line(text)
            return
        label_width = max((len(visible) for visible, _ in rendered), default=0) + 4
        rows: list[Text] = []
        for index in range(0, len(rendered), columns):
            chunk = rendered[index : index + columns]
            line = Text()
            for offset, (visible, text) in enumerate(chunk):
                if offset:
                    line.append("  ")
                line.append_text(text)
                if offset < columns - 1 and offset < len(chunk) - 1:
                    line.append(" " * max(0, label_width - len(visible)))
            rows.append(line)
        for row in rows:
            self.line(row)

    def extra(self, label: str, value: str | Text, *, value_style: str = "loam.text") -> Text:
        value_text = (
            Text(self.text(value), style=value_style)
            if isinstance(value, str)
            else value.copy()
        )
        if value_text.style is None:
            value_text.style = value_style
        padded = f"{label:<8}"
        return _assemble(
            (padded, "loam.muted"),
            value_text,
        )

    def end(
        self,
        closing: str | Text,
        *,
        tone: str = "heading",
        extras: Sequence[Text] = (),
    ) -> None:
        self._ensure_gap()
        if isinstance(closing, str):
            content = Text(self.text(closing), style=f"loam.{tone}" if tone != "heading" else "loam.heading")
        else:
            content = closing.copy()
            if content.style is None:
                content.style = "loam.heading"
        self._print_prefixed(self._node_prefix("◆"), content)
        self._last_was_gap = False
        for extra in extras:
            self._print_prefixed(Text("    "), extra)

    def _banner_title_lines(self) -> list[Text]:
        if self.ascii:
            return [Text(self.text(_BANNER_ASCII), style="loam.accent")]
        width = max(len(line) for line in BANNER_LINES) + 1
        rows: list[Text] = []
        for row in range(len(BANNER_LINES) + 1):
            front = BANNER_LINES[row] if row < len(BANNER_LINES) else ""
            shadow = " " + (BANNER_LINES[row - 1] if row > 0 else "")
            line = Text()
            for col in range(width):
                front_char = front[col] if col < len(front) else " "
                shadow_char = shadow[col] if col < len(shadow) else " "
                if front_char != " ":
                    line.append(front_char, style="loam.accent")
                elif shadow_char != " ":
                    line.append("▓", style="loam.accent.shadow")
                else:
                    line.append(" ")
            line.rstrip()
            rows.append(line)
        return rows

    def banner(self) -> None:
        for line in self._banner_title_lines():
            self._print(_assemble((" ", None), line))
        self._print(Text(""))
        self._print(_assemble((" ", None), (self.text(TAGLINE), "loam.text")))
        version_line = self.text(f"v{package_version()} · local · no LLM calls")
        self._print(_assemble((" ", None), (version_line, "loam.muted")))
        self._print(Text(""))
        self._has_output = False
        self._last_was_gap = True


def make_rail(*, stderr: bool = False) -> Rail:
    return Rail(stderr=stderr)


def render_version() -> None:
    rail = Rail()
    rail._print(
        _assemble(
            (rail.text("loam"), "loam.accent"),
            (" ", None),
            (package_version(), "loam.accent.light"),
        )
    )


def render_error(message: str, hint: str | None = None, *, stderr: bool = True) -> None:
    rail = Rail(stderr=stderr)
    rail.start("Error")
    rail.line(_assemble((rail.glyph("✗"), "loam.error"), (" ", None), (message, "loam.error")))
    if hint:
        rail.line(hint, style="loam.muted")


def render_root_screen() -> None:
    rail = Rail()
    rail.banner()
    rail.start("Commands")
    rail.step("Get started")
    rail.columns(
        [
            ("init", "Set up .loam/ in this project"),
            ("status", "See where the project stands"),
        ],
        label_style="loam.accent",
    )
    rail.step("Daily work")
    rail.columns(
        [
            ("task", "Create, list and update tasks"),
            ("verify", "Run project checks and record evidence"),
        ],
        label_style="loam.accent",
    )
    rail.step("Maintain")
    rail.columns(
        [
            ("check", "Validate the foundation"),
            ("sync", "Mirror skills across agents"),
        ],
        label_style="loam.accent",
    )
    closing = _assemble(
        ("loam", "loam.accent"),
        (" ", None),
        ("<command>", "loam.accent.light"),
        (" ", None),
        ("--help", "loam.accent"),
        ("  " + rail.text("·") + "  ", "loam.muted"),
        ("--json", "loam.accent"),
        ("  " + rail.text("·") + "  ", "loam.muted"),
        ("--cwd", "loam.accent"),
        (" ", None),
        ("PATH", "loam.accent.light"),
    )
    rail.end(closing)


def _option_label(flag: str, metavar: str | None, rail: Rail) -> Text:
    text = Text(flag, style="loam.accent")
    if metavar:
        text.append(" ")
        text.append(rail.text(metavar), style="loam.accent.light")
    return text


def render_command_help(
    *,
    path: str,
    usage: str,
    summary: Sequence[str],
    options: Sequence[tuple[str, str | None, str]],
    commands: Sequence[tuple[str, str]],
    examples: Sequence[tuple[str, str | None]],
    detail: str,
) -> None:
    rail = Rail()
    usage_text = Text()
    usage_text.append("loam", style="loam.accent")
    if path:
        usage_text.append(" ")
        usage_text.append(path, style="loam.accent")
    if usage:
        usage_text.append(" ")
        usage_text.append(rail.text(usage), style="loam.accent.light")
    rail.start_text(usage_text)
    for line in summary[:2]:
        rail.line(line)
    rail.step("Options")
    option_rows: list[tuple[Text, str]] = [
        (_option_label(flag, metavar, rail), description)
        for flag, metavar, description in options
    ]
    rail.columns(option_rows)
    if commands:
        rail.step("Commands")
        rail.columns(
            [(name, description) for name, description in commands],
            label_style="loam.accent",
        )
    rail.step("Examples")
    if examples:
        width = max((len(command) for command, _ in examples), default=0)
        for command, comment in examples:
            text = Text(rail.text(command), style="loam.example")
            if comment:
                text.append(" " * max(5, width - len(command) + 5))
                text.append(rail.text(comment), style="loam.muted")
            rail.line(text)
    else:
        rail.line("none", style="loam.muted")
    closing = _assemble(
        ("More detail: ", "loam.muted"),
        (f"loam help {path}".strip(), "loam.accent"),
    )
    rail.end(closing)


def render_long_help(*, path: str, markup: str) -> None:
    rail = Rail()
    rail.start(f"loam help {path}".strip())
    sections: list[tuple[str | None, list[str]]] = []
    current_title: str | None = None
    current_lines: list[str] = []
    def flush() -> None:
        while current_lines and current_lines[-1] == "":
            current_lines.pop()
        if current_title is not None or current_lines:
            sections.append((current_title, list(current_lines)))

    for raw_line in markup.strip().splitlines():
        stripped = raw_line.strip()
        match = _SECTION_RE.match(stripped)
        if match:
            flush()
            current_title = match.group(1)
            current_lines = []
            continue
        if stripped:
            current_lines.append(stripped)
        elif current_lines and current_lines[-1] != "":
            current_lines.append("")
    flush()
    for title, lines in sections:
        if title:
            rail.step(title)
        for raw in lines:
            if raw == "":
                rail.gap()
                continue
            cleaned = _clean_markup(raw)
            bullet = cleaned.startswith("- ")
            if bullet:
                cleaned = "· " + cleaned[2:]
            rail.line(
                Text.from_markup(cleaned, style="loam.text"),
                hanging="  " if bullet else "",
            )
    closing = f"loam {path} --help" if path else "loam --help"
    rail.end(closing)


def _discovery_init_rows(
    discovery: DiscoveryResult, rail: Rail
) -> list[tuple[str, Text]]:
    overview = "discovered" if discovery.has_structure else "pending"
    overview_style = "loam.success" if discovery.has_structure else "loam.muted"
    conventions = "partial" if discovery.ecosystems else "pending"
    conventions_style = "loam.warning" if discovery.ecosystems else "loam.muted"
    return [
        ("Project overview", Text(rail.text(overview), style=overview_style)),
        ("Conventions", Text(rail.text(conventions), style=conventions_style)),
        ("Architecture", Text(rail.text("pending"), style="loam.muted")),
    ]


def init_start(rail: Rail, project_name: str, discovery: DiscoveryResult) -> None:
    rail.start("loam init", project_name)
    rail.step("Scanning project")
    languages = ", ".join(item.id for item in discovery.ecosystems) or "unknown"
    vcs = "git" if discovery.git.is_repo else "no VCS"
    agents = ", ".join(discovery.existing_agent_files) or "no agent files"
    rail.line(rail.text(f"{languages} · {vcs} · {agents}"), style="loam.muted")


def _questionary_style(rail: Rail) -> Any:
    import questionary

    if rail.console.no_color:
        return questionary.Style([])
    return questionary.Style(
        [
            ("qmark", f"fg:{ACCENT} bold"),
            ("question", "bold"),
            ("pointer", f"fg:{ACCENT} bold"),
            ("selected", f"fg:{ACCENT} bold"),
            ("text", ""),
            ("answer", f"fg:{ACCENT} bold"),
        ]
    )


def prompt_agents_action(rail: Rail) -> str:
    import questionary
    from questionary.prompts import common as questionary_common

    rail.step("AGENTS.md already exists. What should loam do?")
    selected_marker = "o" if rail.ascii else "●"
    unselected_marker = "o" if rail.ascii else "○"
    vars(questionary_common)["INDICATOR_SELECTED"] = selected_marker
    vars(questionary_common)["INDICATOR_UNSELECTED"] = unselected_marker
    choices = [
        questionary.Choice("Merge LOAM guidance into it", value="merge"),
        questionary.Choice("Keep it and report a conflict", value="keep"),
        questionary.Choice("Cancel", value="cancel"),
    ]
    try:
        answer = questionary.select(
            "",
            choices=choices,
            pointer=None,
            use_indicator=True,
            use_shortcuts=False,
            qmark="",
            instruction="",
            style=_questionary_style(rail),
        ).ask()
    except KeyboardInterrupt:
        return "cancel"
    if answer not in {"merge", "keep", "cancel"}:
        return "cancel"
    return str(answer)


_MODULE_CHECKS: tuple[tuple[str, str, bool], ...] = (
    ("config", "config", False),
    ("instructions", "instructions", False),
    ("context", "context", False),
    ("state", "state", True),
    ("tasks", "tasks", False),
    ("features", "features", False),
    ("workflows", "workflows", False),
    ("verification", "verification", False),
    ("documentation", "documentation", True),
    ("tools", "tools", True),
    ("reports", "reports", False),
    ("skills", "skills", False),
    ("agent entry", "entry", True),
)


def _module_planned(
    result: InitResult, module: str
) -> tuple[list[Any], list[Any], list[Any], list[Any], list[Any]]:
    if module == "skills":
        return [], [], [], [], []

    def matching(items: Sequence[Any]) -> list[Any]:
        if module == "entry":
            return [
                item
                for item in items
                if getattr(item, "module", "") == "entry"
                and not str(getattr(item, "path", "")).startswith(".loam/")
            ]
        prefix = f".loam/{module}/"
        return [
            item for item in items if str(getattr(item, "path", "")).startswith(prefix)
        ]

    return (
        matching(result.created),
        matching(result.updated),
        matching(result.conflicts),
        matching(result.current),
        matching(result.preserved),
    )


def _module_has_dir(result: InitResult, module: str) -> bool:
    if module == "skills":
        return bool(result.seeded_skills or result.existing_skills)
    if module == "entry":
        return False
    prefix = f".loam/{module}"
    if (result.root / prefix).exists():
        return True
    return any(
        str(directory).rstrip("/") == prefix or str(directory).startswith(prefix + "/")
        for directory in result.directories
    )


def _module_conflict_reasons(result: InitResult, module: str | None) -> list[str]:
    if module is None or module == "skills":
        return []
    if module == "entry":
        conflicts = [
            conflict
            for conflict in result.conflicts
            if getattr(conflict, "module", "") == "entry"
            and not str(conflict.path).startswith(".loam/")
        ]
    else:
        prefix = f".loam/{module}/"
        conflicts = [
            conflict
            for conflict in result.conflicts
            if str(conflict.path).startswith(prefix)
        ]
    return [
        f"{conflict.path}: {conflict.message or 'existing file differs'}"
        for conflict in conflicts
    ]


def _module_short_detail(
    result: InitResult,
    module: str | None,
    created_items: Sequence[Any],
    updated_items: Sequence[Any],
    conflicts: Sequence[Any],
    current_items: Sequence[Any],
    preserved_items: Sequence[Any],
    has_dir: bool,
) -> str:
    if module == "skills":
        parts: list[str] = []
        if result.seeded_skills:
            parts.append(f"{len(result.seeded_skills)} new")
        if result.existing_skills:
            parts.append(f"{len(result.existing_skills)} existing")
        return " · ".join(parts)
    parts = []
    if created_items:
        parts.append(f"{len(created_items)} new")
    if updated_items:
        parts.append(f"{len(updated_items)} upd")
    if current_items:
        parts.append(f"{len(current_items)} same")
    if preserved_items:
        parts.append(f"{len(preserved_items)} kept")
    if conflicts:
        parts.append(f"{len(conflicts)} conflict")
    if module == "reports" and not parts and has_dir:
        parts.append("dir")
    return " · ".join(parts)


def _module_entries(
    result: InitResult,
) -> list[tuple[str, str, str, list[str], str]]:
    entries: list[tuple[str, str, str, list[str], str]] = []
    for label, module, optional in _MODULE_CHECKS:
        if module == "skills":
            created_items: list[Any] = []
            updated_items: list[Any] = []
            conflicts: list[Any] = []
            current_items: list[Any] = []
            preserved_items: list[Any] = []
            created = bool(result.seeded_skills)
            existing = bool(result.existing_skills)
            current = existing
            preserved = False
            has_dir = created or existing
        else:
            (
                created_items,
                updated_items,
                conflicts,
                current_items,
                preserved_items,
            ) = _module_planned(result, module)
            created = bool(created_items or updated_items)
            current = bool(current_items)
            preserved = bool(preserved_items)
            has_dir = _module_has_dir(result, module)
        if optional and not (created or conflicts or preserved or current or has_dir):
            continue
        detail = _module_short_detail(
            result,
            module,
            created_items,
            updated_items,
            conflicts,
            current_items,
            preserved_items,
            has_dir,
        )
        if result.dry_run:
            if conflicts:
                entries.append(
                    (
                        "✗",
                        label,
                        "loam.error",
                        _module_conflict_reasons(result, module),
                        detail,
                    )
                )
            elif created or (
                module == "reports" and has_dir and not (result.root / ".loam/reports").exists()
            ):
                entries.append(("○", label, "loam.warning", [], detail))
            continue
        if conflicts:
            entries.append(
                (
                    "✗",
                    label,
                    "loam.error",
                    _module_conflict_reasons(result, module),
                    detail,
                )
            )
        elif created or current:
            entries.append(("✓", label, "loam.success", [], detail))
        elif preserved:
            entries.append(("○", label, "loam.warning", [], detail))
        elif has_dir:
            entries.append(("✓", label, "loam.success", [], detail))
        else:
            entries.append(("✗", label, "loam.error", ["not created"], detail))
    return entries


def _render_module_checklist(
    rail: Rail,
    entries: Sequence[tuple[str, str, str, list[str], str]],
    *,
    columns: int = 2,
) -> None:
    has_failures = any(marker == "✗" for marker, _label, _style, _reasons, _detail in entries)
    if has_failures or rail.width < 80:
        for marker, label, style, reasons, detail in entries:
            line = _assemble(
                (rail.glyph(marker), style),
                (" ", None),
                (rail.text(label), "loam.text"),
            )
            if detail:
                line.append(" ")
                line.append_text(Text(f"({rail.text(detail)})", style="loam.muted"))
            rail.line(line)
            for reason in reasons:
                rail.line("  " + reason, style="loam.muted")
    else:
        rail.checklist(
            [
                (
                    marker,
                    label,
                    style,
                    detail,
                )
                for marker, label, style, _reasons, detail in entries
            ],
            columns=columns,
        )


def _init_meta_line(
    rail: Rail,
    label: str,
    value: str,
    *,
    value_style: str = "loam.text",
    label_width: int = 12,
) -> None:
    padded = label.ljust(label_width)
    rail.line(
        _assemble(
            (rail.text(padded), "loam.muted"),
            (rail.text(value), value_style),
        ),
        hanging=" " * label_width,
    )


def _entry_summary(result: InitResult) -> str:
    grouped: list[tuple[list[Any], str]] = [
        (result.created, "create"),
        (result.updated, "update"),
        (result.preserved, "preserved"),
        (result.current, "unchanged"),
        (result.conflicts, "conflict"),
    ]
    parts: list[str] = []
    for items, action in grouped:
        for item in items:
            if getattr(item, "module", "") != "entry":
                continue
            if str(item.path).startswith(".loam/"):
                continue
            path = str(item.path)
            notes: list[str] = []
            if getattr(item, "strategy", "") == "managed-block":
                notes.append("managed block")
            if action != "create":
                notes.append(action)
            parts.append(f"{path} ({', '.join(notes)})" if notes else path)
    return " · ".join(parts)


def _render_init_plan_details(rail: Rail, result: InitResult) -> None:
    _init_meta_line(rail, "Mode", result.mode)
    agents = ", ".join(result.enabled_agents) or "none"
    _init_meta_line(rail, "Agents", agents)
    roots = " · ".join(result.skill_roots.values()) or "none"
    _init_meta_line(rail, "Skill roots", roots)
    changes = (
        f"{len(result.created)} new · {len(result.updated)} update · "
        f"{len(result.preserved)} preserved · {len(result.current)} unchanged · "
        f"{len(result.conflicts)} conflicts"
    )
    _init_meta_line(rail, "Changes", changes)
    _init_meta_line(rail, "Layout", f"{len(result.directories)} directories")
    skills = (
        f"{len(result.seeded_skills)} to seed · "
        f"{len(result.existing_skills)} existing"
    )
    _init_meta_line(rail, "Skills", skills)
    entry = _entry_summary(result)
    if entry:
        _init_meta_line(rail, "Entry files", entry)


def render_init_result(rail: Rail, result: InitResult, *, elapsed: str) -> None:
    entries = _module_entries(result)
    if result.dry_run:
        rail.step("Would create")
        _render_init_plan_details(rail, result)
        rail.gap()
        _render_module_checklist(rail, entries)
        if result.conflicts:
            rail.step("Conflicts")
            for conflict in result.conflicts:
                reason = conflict.message or "existing file differs"
                rail.line(
                    _assemble(
                        (rail.glyph("✗"), "loam.error"),
                        (" ", None),
                        (str(conflict.path), "loam.error"),
                    )
                )
                rail.line(reason, style="loam.muted")
        rail.step("Discovery")
        rail.columns(_discovery_init_rows(result.discovery, rail), gap=5)
        rail.end(
            "Nothing was written",
            tone="warning",
            extras=[
                rail.extra("Report", "not written (dry run)", value_style="loam.muted"),
                rail.extra("Next", "loam init", value_style="loam.accent"),
            ],
        )
        return

    rail.step("Creating foundation")
    _render_module_checklist(rail, entries)
    external_conflicts = [
        conflict
        for conflict in result.conflicts
        if not str(conflict.path).startswith(".loam/")
    ]
    if external_conflicts:
        rail.step("Conflicts")
        for conflict in external_conflicts:
            rail.line(
                _assemble(
                    (rail.glyph("✗"), "loam.error"),
                    (" ", None),
                    (str(conflict.path), "loam.error"),
                )
            )
            rail.line(conflict.message or "existing file differs", style="loam.muted")
    rail.step("Discovery")
    rail.columns(_discovery_init_rows(result.discovery, rail), gap=5)
    if result.exit_code != 0 or result.conflicts:
        closing = "Initialized with conflicts"
        tone = "error"
        next_command = "loam help init"
    else:
        closing = f"Foundation ready in {elapsed}"
        tone = "success"
        next_command = "loam status"
    report_value = result.report_path or "not written"
    rail.end(
        closing,
        tone=tone,
        extras=[
            rail.extra("Report", report_value, value_style="loam.text"),
            rail.extra("Next", next_command, value_style="loam.accent"),
        ],
    )


def finish_init_cancelled(rail: Rail) -> None:
    rail.step("Cancelled")
    rail.line("No files were written.")
    rail.end(
        "Cancelled",
        tone="warning",
        extras=[rail.extra("Next", "loam init", value_style="loam.accent")],
    )

_STATUS_CONTEXT_LABELS = {
    "Project Overview": "Project overview",
    "Architecture": "Architecture",
    "Conventions": "Conventions",
    "Constraints": "Constraints",
    "Glossary": "Glossary",
}


def _status_context_status(status: str) -> tuple[str, str]:
    lowered = status.strip().lower()
    if lowered == "complete":
        return "discovered", "loam.success"
    if lowered == "partial":
        return "partial", "loam.warning"
    return "pending", "loam.muted"


def suggested_next_command(initialized: bool, report: StatusReport | None) -> str:
    if not initialized or report is None:
        return "loam init"
    command = report.next_step.get("command")
    if command:
        return command
    if report.tasks_blocked > 0:
        return "loam task list --status blocked"
    if (report.last_verification or "").lower() == "failed":
        return "loam verify"
    return "loam task list"


def render_status_uninitialized(project_name: str) -> None:
    rail = Rail()
    rail.start("loam status", project_name)
    rail.step("Foundation")
    rail.line(
        _assemble(
            (rail.glyph("●"), "loam.warning"),
            (" ", None),
            ("not initialized", "loam.warning"),
        )
    )
    closing = _assemble(
        ("Next  ", "loam.muted"),
        (suggested_next_command(False, None), "loam.accent"),
    )
    rail.end(closing)


def render_status(report: StatusReport) -> None:
    rail = Rail()
    rail.start("loam status", report.project_name)
    rail.step("Foundation")
    health = report.health.lower()
    health_style = {
        "healthy": "loam.success",
        "unchecked": "loam.warning",
        "needs attention": "loam.error",
    }.get(health, "loam.warning")
    rail.line(
        _assemble(
            (rail.glyph("●"), health_style),
            (" ", None),
            (rail.text(health), health_style),
        )
    )
    rail.step("Discovery")
    rows: list[tuple[str, Text]] = []
    for item in report.context:
        display_status, style = _status_context_status(item.status)
        label = _STATUS_CONTEXT_LABELS.get(item.label, item.label)
        prefix = f"{rail.glyph('✓')} " if style == "loam.success" else ""
        rows.append((label, Text(rail.text(prefix + display_status), style=style)))
    rail.columns(rows, label_style="loam.heading", gap=5)
    rail.step("Tasks")
    rail.line(
        rail.text(
            f"{report.tasks_backlog} backlog · {report.tasks_active} active · "
            f"{report.tasks_blocked} blocked · {report.tasks_completed} done"
        )
    )
    rail.step("Verification")
    last = report.last_verification
    if last is None:
        rail.line(
            _assemble(
                (rail.glyph("○"), "loam.muted"),
                (" ", None),
                (rail.text("not run"), "loam.muted"),
            )
        )
    elif last.lower() == "passed":
        rail.line(
            _assemble(
                (rail.glyph("✓"), "loam.success"),
                (" ", None),
                (rail.text("last run passed"), "loam.success"),
            )
        )
    elif last.lower() == "failed":
        rail.line(
            _assemble(
                (rail.glyph("✗"), "loam.error"),
                (" ", None),
                (rail.text("last run failed"), "loam.error"),
            )
        )
    else:
        rail.line(rail.text(last.lower()), style="loam.muted")
    closing = _assemble(
        ("Next  ", "loam.muted"),
        (suggested_next_command(True, report), "loam.accent"),
    )
    rail.end(closing)


def render_check(report: CheckReport, *, project_name: str) -> None:
    rail = Rail()
    rail.start("loam check", project_name)
    rail.step("Categories")
    passed = 0
    failed = 0
    failing_categories = [category for category in report.categories if category.errors]
    if failing_categories:
        for category in report.categories:
            if category.errors:
                failed += 1
                rail.line(
                    _assemble(
                        (rail.glyph("✗"), "loam.error"),
                        (" ", None),
                        (category.display_name, "loam.heading"),
                    )
                )
                first = category.errors[0]
                reason = f"[{first.code}] {first.message}"
                rail.line("  " + reason, style="loam.muted", hanging="  ")
            else:
                passed += 1
                rail.line(
                    _assemble(
                        (rail.glyph("✓"), "loam.success"),
                        (" ", None),
                        (category.display_name, "loam.heading"),
                    )
                )
    else:
        passed = len(report.categories)
        rail.checklist(
            [
                (rail.glyph("✓"), category.display_name, "loam.success", "")
                for category in report.categories
            ],
            columns=2,
        )
    findings = [
        finding for category in report.categories for finding in category.findings
    ]
    if findings:
        rail.step(f"Issues ({len(findings)})")
        for finding in findings:
            if finding.severity == "error":
                marker, style = "✗", "loam.error"
            elif finding.severity == "warning":
                marker, style = "○", "loam.warning"
            else:
                marker, style = "·", "loam.muted"
            rail.line(
                _assemble(
                    (rail.glyph(marker), style),
                    (" ", None),
                    (f"[{finding.code}]", "loam.muted"),
                    (" ", None),
                    (finding.message, style),
                ),
                hanging="  ",
            )
            path_is_visible = bool(
                finding.path
                and Path(finding.path).name not in finding.message
            )
            if finding.severity == "error":
                if path_is_visible and finding.path:
                    rail.line(f"  path: {finding.path}", style="loam.muted", hanging="  ")
                if finding.hint:
                    rail.line(f"  hint: {finding.hint}", style="loam.muted", hanging="  ")
            elif path_is_visible and finding.path:
                rail.line(f"  path: {finding.path}", style="loam.muted", hanging="  ")
    rail.step("Summary")
    warning_count = len(report.warnings)
    summary = _assemble(
        (f"{passed}", "loam.success"),
        (rail.text(" passed · "), "loam.text"),
        (f"{failed}", "loam.error" if failed else "loam.success"),
        (rail.text(" failed · "), "loam.text"),
        (f"{warning_count}", "loam.warning" if warning_count else "loam.success"),
        (rail.text(" warnings"), "loam.text"),
    )
    rail.line(summary)
    ok = not report.errors
    closing = "Check passed" if ok else "Check failed"
    extras = []
    if report.report_path:
        extras.append(rail.extra("Report", report.report_path, value_style="loam.text"))
    extras.append(
        rail.extra(
            "Next",
            "loam status" if ok else "loam check",
            value_style="loam.accent",
        )
    )
    rail.end(closing, tone="success" if ok else "error", extras=extras)


def _verify_status_style(status: str) -> tuple[str, str]:
    if status == "passed":
        return "✓", "loam.success"
    if status in {"failed", "error", "timeout"}:
        return "✗", "loam.error"
    return "○", "loam.muted"


def _verify_status_label(status: str) -> str:
    return {
        "passed": "passed",
        "failed": "failed",
        "error": "error",
        "timeout": "timeout",
        "skipped": "skipped",
    }.get(status, status)


def render_verify(report: VerifyReport, *, project_name: str) -> None:
    rail = Rail()
    rail.start("loam verify", project_name)
    rail.step("Checks")
    if report.task_id:
        rail.line(_assemble(("Task  ", "loam.muted"), (report.task_id, "loam.accent")))
    if report.scope != "all":
        rail.line(_assemble(("Scope  ", "loam.muted"), (report.scope, "loam.text")))
    if not report.results:
        rail.line("none", style="loam.muted")
    for result in report.results:
        marker, style = _verify_status_style(result.status)
        label = _verify_status_label(result.status)
        rail.line(
            _assemble(
                (rail.glyph(marker), style),
                (" ", None),
                (result.name, "loam.text"),
                ("  ", None),
                (label, style),
            )
        )
        if result.status in {"failed", "error", "timeout"}:
            reason = result.error or (
                f"exit code {result.exit_code}" if result.exit_code is not None else "failed"
            )
            if result.status == "timeout" and result.error:
                reason = result.error
            rail.line("  " + reason, style="loam.muted")
        elif result.status == "skipped" and result.skip_reason:
            rail.line("  " + result.skip_reason, style="loam.muted")
    if report.status != "passed":
        failure_lines = failure_output_lines(report)
        if failure_lines:
            rail.step("Failure output")
            for line in failure_lines:
                match = re.match(r"^\[[^\]]+\]\s+(?:Failed|Error|Timeout)\b", line)
                style = "loam.error" if match or line.startswith("[") else "loam.text"
                rail.line(line, style=style)
    rail.step("Summary")
    summary = _assemble(
        (str(report.executed_count), "loam.text"),
        (rail.text(" executed · "), "loam.text"),
        (str(report.passed_count), "loam.success"),
        (rail.text(" passed · "), "loam.text"),
        (str(report.failed_count), "loam.error" if report.failed_count else "loam.success"),
        (rail.text(" failed · "), "loam.text"),
        (str(report.skipped_count), "loam.muted"),
        (rail.text(" skipped · "), "loam.text"),
        (f"{report.duration_ms / 1000:.1f}s", "loam.muted"),
    )
    rail.line(summary)
    passed = report.status == "passed"
    extras = []
    if report.report_path:
        extras.append(rail.extra("Report", report.report_path, value_style="loam.text"))
    if passed:
        next_command = (
            f"loam task update {report.task_id} --status completed"
            if report.task_id
            else "loam status"
        )
    else:
        next_command = "loam verify"
    extras.append(rail.extra("Next", next_command, value_style="loam.accent"))
    rail.end(
        "Verification passed" if passed else "Verification failed",
        tone="success" if passed else "error",
        extras=extras,
    )


def _sync_action_text(action: Any, rail: Rail) -> str:
    source = getattr(action, "source", None) or ""
    target = getattr(action, "target", None) or ""
    detail = f" ({action.message})" if getattr(action, "message", None) else ""
    if source and target:
        return f"{action.kind} {action.skill}  {source} -> {target}{detail}"
    if target:
        return f"{action.kind} {action.skill}  -> {target}{detail}"
    return f"{action.kind} {action.skill}{detail}"


def render_sync(result: SyncResult, *, project_name: str) -> None:
    rail = Rail()
    rail.start("loam sync", project_name)
    if result.check:
        rail.step("Mode")
        rail.line("check (no files written)")
    rail.step("Skills")
    rail.line(
        _assemble(
            (str(len(result.in_sync)), "loam.success"),
            (rail.text(" in sync"), "loam.text"),
        )
    )
    action_label = "Pending actions" if result.check else "Actions"
    if result.skill_actions:
        rail.step(action_label)
        for action in result.skill_actions:
            style = "loam.warning" if result.check else "loam.text"
            marker = rail.glyph("○") if result.check else rail.glyph("·")
            rail.line(
                _assemble(
                    (marker + " ", style),
                    (rail.text(_sync_action_text(action, rail)), style),
                )
            )
    if result.entry_actions:
        rail.step("Entry files")
        for entry in result.entry_actions:
            style = "loam.warning" if result.check else "loam.text"
            rail.line(
                _assemble(
                    (entry.path, "loam.text"),
                    ("  ", None),
                    (entry.action, style),
                )
            )
    if result.conflicts:
        rail.step("Conflicts")
        for conflict in result.conflicts:
            rail.line(
                _assemble(
                    (rail.glyph("✗"), "loam.error"),
                    (" ", None),
                    (conflict.skill, "loam.error"),
                )
            )
            rail.line(conflict.message, style="loam.muted")
    if result.conflicts:
        closing = "Sync conflicts remain"
        tone = "error"
        next_command = "loam help sync"
    elif result.check and result.pending:
        closing = "Sync changes pending"
        tone = "warning"
        next_command = "loam sync"
    elif result.check:
        closing = "Skills in sync"
        tone = "success"
        next_command = "loam check"
    elif result.changed:
        closing = "Skills synced"
        tone = "success"
        next_command = "loam check"
    else:
        closing = "Already in sync"
        tone = "success"
        next_command = "loam check"
    rail.end(
        closing,
        tone=tone,
        extras=[rail.extra("Next", next_command, value_style="loam.accent")],
    )


def render_task_created(
    record: TaskRecord, warnings: list[str], sections: list[str], *, project_name: str
) -> None:
    rail = Rail()
    rail.start("loam task create", project_name)
    rail.step("Task created")
    rail.line(
        _assemble(
            (record.id, "loam.accent"),
            ("  ", None),
            (record.title, "loam.heading"),
        )
    )
    rail.line(
        rail.text(
            f"status {record.status} · priority {record.priority} · "
            f"{record.relative_path} · {len(sections)} sections"
        ),
        style="loam.muted",
    )
    if warnings:
        rail.step("Warnings")
        for warning in warnings:
            rail.line(
                _assemble(
                    (rail.glyph("○"), "loam.warning"),
                    (" ", None),
                    (warning, "loam.warning"),
                )
            )
    rail.end(
        f"Task {record.id} ready",
        tone="success",
        extras=[
            rail.extra(
                "Next",
                f"loam task show {record.id}",
                value_style="loam.accent",
            )
        ],
    )


def render_task_list(records: list[TaskRecord], *, project_name: str) -> None:
    rail = Rail()
    rail.start("loam task list", project_name)
    if not records:
        rail.step("Tasks")
        rail.line("No tasks found.", style="loam.muted")
        rail.end(
            "No tasks found",
            tone="warning",
            extras=[rail.extra("Next", "loam task create", value_style="loam.accent")],
        )
        return
    groups: list[tuple[str, list[TaskRecord]]] = []
    for record in records:
        status = record.status.capitalize()
        if not groups or groups[-1][0] != status:
            groups.append((status, [record]))
        else:
            groups[-1][1].append(record)
    for status, group in groups:
        rail.step(status)
        for record in group:
            rail.line(
                _assemble(
                    (record.id, "loam.accent"),
                    ("  ", None),
                    (_strip_markdown(record.title), "loam.text"),
                    (rail.text(" · "), "loam.muted"),
                    (record.priority, "loam.accent.light"),
                    (rail.text(" · "), "loam.muted"),
                    (str(record.meta.get("updated", "")), "loam.muted"),
                ),
                hanging=" " * (len(record.id) + 2),
            )
    rail.end(
        f"{len(records)} tasks",
        tone="success",
        extras=[
            rail.extra(
                "Next",
                f"loam task show {records[0].id}",
                value_style="loam.accent",
            )
        ],
    )


def _task_body_sections(body: str) -> list[tuple[str, list[str]]]:
    clean = re.sub(r"<!--.*?-->", "", body, flags=re.DOTALL)
    sections: list[tuple[str, list[str]]] = []
    title: str | None = None
    lines: list[str] = []

    def flush() -> None:
        while lines and lines[-1] == "":
            lines.pop()
        if title is not None and lines:
            sections.append((title, list(lines)))

    for raw_line in clean.splitlines():
        stripped = raw_line.strip()
        if not stripped:
            if lines and lines[-1] != "":
                lines.append("")
            continue
        heading = re.match(r"^#{1,6}\s+(.*)$", stripped)
        if heading:
            flush()
            title = _strip_markdown(heading.group(1)).strip() or "Section"
            lines = []
            continue
        cleaned = _strip_markdown(raw_line).strip()
        if not cleaned:
            continue
        if title is None:
            title = "Content"
        lines.append(cleaned)
    flush()
    return sections


def render_task_show(record: TaskRecord, *, project_name: str) -> None:
    rail = Rail()
    rail.start("loam task show", project_name)
    rail.step("Task")
    rail.line(
        _assemble(
            (record.id, "loam.accent"),
            ("  ", None),
            (_strip_markdown(record.title), "loam.heading"),
        )
    )
    rows = [
        ("Status", record.status),
        ("Priority", record.priority),
        ("Location", record.relative_path),
    ]
    if record.features:
        rows.append(("Features", ", ".join(record.features)))
    if record.depends_on:
        rows.append(("Depends on", ", ".join(record.depends_on)))
    raw_checks = record.meta.get("checks") or []
    if isinstance(raw_checks, list) and raw_checks:
        rows.append(("Checks", ", ".join(str(item) for item in raw_checks)))
    rail.columns(rows, label_style="loam.heading", value_style="loam.text", gap=2)
    sections = _task_body_sections(record.body)
    if sections:
        for title, lines in sections:
            rail.step(title)
            for line in lines:
                if line == "":
                    rail.gap()
                    continue
                bullet = line.startswith(("· ", "○ "))
                rail.line(line, hanging="  " if bullet else "")
    else:
        rail.step("Content")
        rail.line("No content yet.", style="loam.muted")
    rail.end(
        f"Task {record.id}",
        tone="heading",
        extras=[
            rail.extra(
                "Next",
                f"loam task update {record.id} --status active",
                value_style="loam.accent",
            )
        ],
    )


def render_task_updated(
    before: TaskRecord, after: TaskRecord, *, project_name: str
) -> None:
    rail = Rail()
    rail.start("loam task update", project_name)
    rail.step("Task updated")
    rail.line(
        _assemble(
            (after.id, "loam.accent"),
            ("  ", None),
            (after.title, "loam.heading"),
        )
    )
    changes: list[tuple[str, str, str]] = []
    if before.title != after.title:
        changes.append(("title", before.title, after.title))
    if before.status != after.status:
        changes.append(("status", before.status, after.status))
    if before.priority != after.priority:
        changes.append(("priority", before.priority, after.priority))
    if before.features != after.features:
        old_features = ", ".join(before.features) if before.features else "(none)"
        new_features = ", ".join(after.features) if after.features else "(none)"
        changes.append(("features", old_features, new_features))
    if before.relative_path != after.relative_path:
        changes.append(("location", before.relative_path, after.relative_path))
    for field, old, new in changes:
        rail.line(
            _assemble(
                (f"{field}  ", "loam.muted"),
                (old, "loam.muted"),
                (rail.text(" -> "), "loam.accent"),
                (new, "loam.text"),
            )
        )
    rail.end(
        f"Task {after.id} updated",
        tone="success",
        extras=[
            rail.extra(
                "Next",
                f"loam task show {after.id}",
                value_style="loam.accent",
            )
        ],
    )


def render_help_option() -> str:
    return HELP_OPTION_HELP


def project_label(root: Path) -> str:
    return root.name or str(root)

