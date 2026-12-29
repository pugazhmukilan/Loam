from __future__ import annotations

from loam.core import layout
from loam.core.check.types import CheckContext, Finding
from loam.core.check.validators.common import finding
from loam.core.template.manifest import load_manifest

CATEGORY = "structure"


def validate(ctx: CheckContext) -> list[Finding]:
    root = ctx.root
    loam = root / layout.FOUNDATION_DIR
    findings: list[Finding] = []
    manifest = load_manifest()
    reported: set[str] = set()

    def missing_file(path: str, message: str, code: str = "STRUCTURE_MISSING_FILE") -> None:
        if path in reported:
            return
        reported.add(path)
        findings.append(
            finding(
                CATEGORY,
                "error",
                code,
                message,
                path=path,
                hint="Run `loam init` to restore missing foundation files without overwriting your edits.",
            )
        )

    agents = root / layout.AGENTS_FILE
    if not agents.is_file():
        missing_file(layout.AGENTS_FILE, f"Required entry file is missing: {layout.AGENTS_FILE}")

    for config_file in (layout.FOUNDATION_FILE, layout.PROJECT_FILE):
        project_rel = f"{layout.FOUNDATION_DIR}/{config_file}"
        if not (root / project_rel).is_file():
            missing_file(project_rel, f"Required configuration file is missing: {project_rel}")

    for directory in manifest.directories:
        project_rel = f"{layout.FOUNDATION_DIR}/{directory}"
        if not (root / project_rel).is_dir():
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "STRUCTURE_MISSING_DIR",
                    f"Required directory is missing: {project_rel}",
                    path=project_rel,
                    hint="Run `loam init` to restore missing directories.",
                )
            )

    for asset in manifest.assets:
        if asset.root != "foundation" or not asset.required:
            continue
        project_rel = f"{layout.FOUNDATION_DIR}/{asset.target}"
        if not (root / project_rel).is_file():
            missing_file(
                project_rel,
                f"Required foundation file is missing: {project_rel}",
            )

    for keep in manifest.gitkeep:
        project_rel = f"{layout.FOUNDATION_DIR}/{keep}"
        target = root / project_rel
        if not target.is_file():
            folder = target.parent
            empty = not folder.is_dir() or not any(folder.iterdir())
            if empty:
                findings.append(
                    finding(
                        CATEGORY,
                        "info",
                        "STRUCTURE_GITKEEP_MISSING",
                        f"Empty foundation directory has no .gitkeep: {project_rel}",
                        path=project_rel,
                        hint="Run `loam init` to restore placeholder files.",
                    )
                )

    if not loam.is_dir():
        findings.append(
            finding(
                CATEGORY,
                "error",
                "STRUCTURE_MISSING_DIR",
                f"Foundation directory is missing: {layout.FOUNDATION_DIR}",
                path=layout.FOUNDATION_DIR,
            )
        )
    return findings
