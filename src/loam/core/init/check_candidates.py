from __future__ import annotations

from dataclasses import dataclass

from loam.core.discovery.types import DiscoveryResult

_PYTHON_GLOBS = ("**/*.py",)
_NODE_GLOBS = (
    "**/*.js",
    "**/*.jsx",
    "**/*.ts",
    "**/*.tsx",
    "**/*.mjs",
    "**/*.cjs",
)
_DART_GLOBS = ("**/*.dart",)
_GO_GLOBS = ("**/*.go",)
_RUST_GLOBS = ("**/*.rs",)


@dataclass(frozen=True)
class CheckCandidate:
    id: str
    name: str
    level: str
    command: str
    source: str
    applies_to: tuple[str, ...] = ()
    label: str = ""


@dataclass(frozen=True)
class _ToolCandidate:
    markers: tuple[str, ...]
    id: str
    name: str
    level: str
    command: str
    applies_to: tuple[str, ...]
    script_ecosystem: str | None = None


_LINTER_CANDIDATES = (
    _ToolCandidate(
        markers=("ruff.toml", ".ruff.toml"),
        id="lint-python",
        name="Ruff lint",
        level="linting",
        command="ruff check .",
        applies_to=_PYTHON_GLOBS,
    ),
    _ToolCandidate(
        markers=(".flake8",),
        id="lint-python",
        name="Flake8 lint",
        level="linting",
        command="flake8 .",
        applies_to=_PYTHON_GLOBS,
    ),
    _ToolCandidate(
        markers=(".pylintrc",),
        id="lint-python",
        name="Pylint lint",
        level="linting",
        command="pylint .",
        applies_to=_PYTHON_GLOBS,
    ),
    _ToolCandidate(
        markers=(
            ".eslintrc",
            ".eslintrc.json",
            ".eslintrc.js",
            "eslint.config.js",
            "eslint.config.mjs",
        ),
        id="lint-node",
        name="ESLint lint",
        level="linting",
        command="eslint .",
        applies_to=_NODE_GLOBS,
        script_ecosystem="node",
    ),
    _ToolCandidate(
        markers=(".golangci.yml",),
        id="lint-go",
        name="golangci-lint",
        level="linting",
        command="golangci-lint run",
        applies_to=_GO_GLOBS,
    ),
    _ToolCandidate(
        markers=("clippy.toml",),
        id="lint-rust",
        name="Clippy lint",
        level="linting",
        command="cargo clippy -- -D warnings",
        applies_to=_RUST_GLOBS,
    ),
    _ToolCandidate(
        markers=("analysis_options.yaml",),
        id="lint-dart",
        name="Flutter analyze",
        level="linting",
        command="flutter analyze",
        applies_to=_DART_GLOBS,
    ),
)

_FORMATTER_CANDIDATES = (
    _ToolCandidate(
        markers=("ruff.toml", ".ruff.toml"),
        id="format-python",
        name="Ruff format check",
        level="formatting",
        command="ruff format --check .",
        applies_to=_PYTHON_GLOBS,
    ),
    _ToolCandidate(
        markers=(
            ".prettierrc",
            ".prettierrc.json",
            ".prettierrc.js",
            "prettier.config.js",
            "prettier.config.cjs",
        ),
        id="format-node",
        name="Prettier format check",
        level="formatting",
        command="prettier --check .",
        applies_to=_NODE_GLOBS,
        script_ecosystem="node",
    ),
    _ToolCandidate(
        markers=(".rustfmt.toml",),
        id="format-rust",
        name="Rustfmt check",
        level="formatting",
        command="cargo fmt -- --check",
        applies_to=_RUST_GLOBS,
    ),
)

_TYPECHECKER_CANDIDATES = (
    _ToolCandidate(
        markers=("mypy.ini", ".mypy.ini"),
        id="typecheck-python",
        name="mypy type check",
        level="type-checking",
        command="mypy .",
        applies_to=_PYTHON_GLOBS,
    ),
    _ToolCandidate(
        markers=("pyrightconfig.json",),
        id="typecheck-python",
        name="Pyright type check",
        level="type-checking",
        command="pyright",
        applies_to=_PYTHON_GLOBS,
    ),
    _ToolCandidate(
        markers=("tsconfig.json",),
        id="typecheck-ts",
        name="TypeScript type check",
        level="type-checking",
        command="tsc --noEmit",
        applies_to=_NODE_GLOBS,
        script_ecosystem="node",
    ),
)


def _unique_id(base: str, used: set[str]) -> str:
    if base not in used:
        return base
    index = 2
    while f"{base}-{index}" in used:
        index += 1
    return f"{base}-{index}"


def _node_script_covers(level: str, discovery: DiscoveryResult) -> bool:
    return any(
        script.suggested_level == level and script.source.endswith("package.json")
        for script in discovery.scripts
    )


def collect_check_candidates(discovery: DiscoveryResult) -> list[CheckCandidate]:
    candidates: list[CheckCandidate] = []
    used_ids: set[str] = set()

    for script in discovery.scripts:
        candidate_id = _unique_id(script.name, used_ids)
        used_ids.add(candidate_id)
        candidates.append(
            CheckCandidate(
                id=candidate_id,
                name=script.name,
                level=script.suggested_level or "static-analysis",
                command=script.command,
                source=script.source,
                label=f"script `{script.name}`",
            )
        )

    evidence_groups = (
        (discovery.config_evidence.linter, _LINTER_CANDIDATES),
        (discovery.config_evidence.formatter, _FORMATTER_CANDIDATES),
        (discovery.config_evidence.typechecker, _TYPECHECKER_CANDIDATES),
    )
    for evidence, definitions in evidence_groups:
        evidence_set = set(evidence)
        for definition in definitions:
            source = next(
                (marker for marker in definition.markers if marker in evidence_set),
                None,
            )
            if source is None:
                continue
            if definition.script_ecosystem == "node" and _node_script_covers(
                definition.level, discovery
            ):
                continue
            candidate_id = _unique_id(definition.id, used_ids)
            used_ids.add(candidate_id)
            candidates.append(
                CheckCandidate(
                    id=candidate_id,
                    name=definition.name,
                    level=definition.level,
                    command=definition.command,
                    source=source,
                    applies_to=definition.applies_to,
                )
            )
    return candidates
