from __future__ import annotations


class LoamError(Exception):
    """Structured error carrying a stable code, hint, and exit code."""

    def __init__(
        self,
        code: str,
        message: str,
        *,
        hint: str | None = None,
        exit_code: int = 2,
        path: str | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.hint = hint
        self.exit_code = exit_code
        self.path = path


class TemplateError(LoamError):
    def __init__(self, message: str) -> None:
        super().__init__("TEMPLATE_ERROR", message, exit_code=2)


class FrontmatterError(LoamError):
    def __init__(self, message: str, *, path: str | None = None) -> None:
        super().__init__(
            "FRONTMATTER_INVALID", message, hint=path, exit_code=1, path=path
        )
