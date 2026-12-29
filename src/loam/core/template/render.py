from __future__ import annotations

import re

from loam.core.errors import TemplateError

_PLACEHOLDER_RE = re.compile(r"\{\{\s*([A-Za-z0-9_.-]+)\s*\}\}")


def render_strict(text: str, variables: dict[str, str]) -> str:
    def replace(match: re.Match[str]) -> str:
        key = match.group(1)
        if key not in variables:
            raise TemplateError(f"Unknown template placeholder: {{{{ {key} }}}}")
        return variables[key]

    return _PLACEHOLDER_RE.sub(replace, text)


def find_placeholders(text: str) -> list[str]:
    return [match.group(1) for match in _PLACEHOLDER_RE.finditer(text)]
