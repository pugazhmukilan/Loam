from __future__ import annotations

import re

from rich.text import Text

_TITLES = {
    "Agent Foundation Initialization",
    "Agent Foundation Status",
    "Foundation Validation",
    "Verification Report",
    "Skill Synchronization",
    "Task Created",
    "Task Updated",
    "Tasks",
}

_SUCCESS_VALUES = {
    "Healthy",
    "Passed",
    "Complete",
    "Completed",
    "Synced",
    "Initialized",
    "Yes",
    "Discovered",
    "Ready",
}
_WARNING_VALUES = {
    "Initialized with conflicts",
    "Needs attention",
    "Pending",
    "Pending investigation",
    "Partially discovered",
    "Unchecked",
    "Would initialize (dry run)",
    "Warnings",
    "Not run",
    "Blocked",
    "Not Required",
    "Skipped",
}
_ERROR_VALUES = {"Failed", "Conflicts", "Error", "Timeout"}
_INFO_VALUES = {"Active", "Executed", "Check (no files written)"}
_PATH_KEYS = {"Skill Roots", "Location", "Project", "Report", "Found", "path"}
_FAILURE_MARKER_RE = re.compile(
    r"^\[[^\]]+\]\s+(?:Failed|Error|Timeout|FAILED|ERROR|TIMEOUT)\b"
)

_TASK_LINE_RE = re.compile(r"^  (TASK-\d+)(\s+.*)$")
_KEY_VALUE_RE = re.compile(r"^([A-Za-z][A-Za-z0-9 _-]*):(?: (.*))?$")


def _value_style(value: str) -> str | None:
    stripped = value.strip()
    if stripped in _SUCCESS_VALUES:
        return "loam.success"
    if stripped in _ERROR_VALUES:
        return "loam.error"
    if stripped in _WARNING_VALUES:
        return "loam.warning"
    if stripped in _INFO_VALUES:
        return "loam.info"
    if stripped.startswith(("[fail]", "[error]", "[timeout]", "[blocked]")):
        return "loam.error"
    if stripped.startswith(("[pass]", "[skip]")):
        return "loam.success" if stripped.startswith("[pass]") else "loam.muted"
    return None


def _append_value(text: Text, key: str, value: str, section: str) -> None:
    stripped = value.strip()
    if key in _PATH_KEYS and stripped not in {"(none)", ""}:
        text.append(value, style="loam.path")
        return
    if key.lower() == "hint":
        text.append(value, style="loam.muted")
        return
    if key in {"In Sync", "Needs Update"} and stripped.isdigit():
        style = "loam.success" if stripped != "0" and key == "In Sync" else (
            "loam.warning" if stripped != "0" else "loam.success"
        )
        text.append(value, style=style)
        return
    if " -> " in stripped:
        before, after = stripped.split(" -> ", 1)
        text.append(before, style=_value_style(before) or "loam.muted")
        text.append(" -> ", style="loam.accent")
        text.append(after, style=_value_style(after) or "loam.value")
        return
    if section in {"created", "updated", "preserved"} and stripped not in {"(none)", ""}:
        text.append(value, style="loam.path")
        return
    if key in {"ID", "Task"} and stripped.startswith("TASK-"):
        text.append(value, style="loam.command")
        return
    value_style = _value_style(stripped)
    if value_style is not None:
        text.append(value, style=value_style)
        return
    if stripped in {"(none)", ""}:
        text.append(value, style="loam.muted")
        return
    text.append(value, style="loam.value")


def _is_pathish(line: str) -> bool:
    stripped = line.strip()
    if not stripped or " " in stripped:
        return False
    return (
        stripped.startswith((".", "/", "\\"))
        or "/" in stripped
        or "\\" in stripped
        or re.search(r"\.[A-Za-z0-9]{1,8}$", stripped) is not None
    )


def style_plain_output(text: str) -> Text:
    output = Text()
    lines = text.split("\n")
    in_code = False
    section = ""
    severity: str | None = None

    for index, line in enumerate(lines):
        if index:
            output.append("\n")
        if line == "":
            continue
        stripped = line.strip()
        indent = len(line) - len(line.lstrip(" "))

        if stripped.startswith("```"):
            in_code = not in_code
            output.append(line, style="loam.muted")
            continue
        if in_code:
            output.append(line)
            continue

        if indent == 0:
            severity = None
            if stripped in _TITLES:
                output.append(stripped, style="loam.title")
                section = ""
                continue
            if stripped.startswith("Error:"):
                output.append(line, style="loam.error")
                continue
            if stripped.startswith("Hint:"):
                output.append(line, style="loam.warning")
                continue
            if stripped.endswith(":"):
                output.append(stripped, style="loam.section")
                section = stripped[:-1].strip().lower()
                continue
            if stripped.startswith("#"):
                output.append(stripped, style="loam.title")
                continue
            match = _KEY_VALUE_RE.match(line)
            if match:
                key = match.group(1)
                value = match.group(2) or ""
                output.append(key, style="loam.label")
                output.append(":")
                if value:
                    output.append(" ")
                    _append_value(output, key, value, section)
                else:
                    section = key.lower()
                continue
            output.append(line)
            continue

        if stripped in {"ERROR:", "WARNING:", "INFO:"}:
            style = {
                "ERROR:": "loam.error",
                "WARNING:": "loam.warning",
                "INFO:": "loam.info",
            }[stripped]
            severity = stripped[:-1].lower()
            output.append(stripped, style=style)
            continue

        if section == "failure output":
            if _FAILURE_MARKER_RE.match(stripped):
                output.append(line, style="loam.error")
            else:
                output.append(line, style="loam.value")
            continue

        if stripped.startswith("- "):
            if section in {"conflicts"}:
                style = "loam.error"
            elif section in {"attention", "warnings"}:
                style = "loam.warning"
            else:
                output.append(" " * indent + "- ", style="loam.accent")
                output.append(stripped[2:])
                continue
            output.append(line, style=style)
            continue

        task_match = _TASK_LINE_RE.match(line)
        if task_match:
            output.append("  ")
            output.append(task_match.group(1), style="loam.command")
            rest = task_match.group(2)
            priority_match = re.search(r"\[([^\]]+)\]", rest)
            if priority_match:
                output.append(rest[: priority_match.start()])
                output.append(priority_match.group(0), style="loam.accent")
                output.append(rest[priority_match.end() :])
            else:
                output.append(rest)
            continue

        match = _KEY_VALUE_RE.match(stripped)
        if match:
            key = match.group(1)
            value = match.group(2) or ""
            key_style = {
                "error": "loam.error",
                "warning": "loam.warning",
                "info": "loam.info",
            }.get(severity or "")
            output.append(" " * indent)
            output.append(key, style=key_style or "loam.label")
            output.append(":")
            if value:
                output.append(" ")
                _append_value(output, key, value, section)
            continue

        if stripped.startswith("[") and "]" in stripped:
            style = {
                "error": "loam.error",
                "warning": "loam.warning",
                "info": "loam.info",
            }.get(severity or "", "loam.warning")
            output.append(line, style=style)
            continue

        if section in {"report", "initialization report"} or (
            section in {"created", "updated", "preserved"} and _is_pathish(stripped)
        ):
            output.append(" " * indent, style="loam.path")
            output.append(stripped, style="loam.path")
            continue

        if section in {"conflicts"}:
            output.append(line, style="loam.error")
            continue

        output.append(line)

    return output
