from __future__ import annotations

import re
from pathlib import Path

from loam.core.check.types import CheckContext, Finding
from loam.core.check.validators.common import check_relative_links, finding, rel
from loam.core.errors import FrontmatterError
from loam.core.fs.safe_write import read_text_exact
from loam.core.markdown.frontmatter import parse_document

CATEGORY = "skills"
_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def _scan_root(root: Path, root_rel: str, findings: list[Finding]) -> None:
    base = root / root_rel
    if not base.is_dir():
        return
    declared_names: dict[str, Path] = {}
    for directory in sorted(base.iterdir()):
        if not directory.is_dir() or directory.name.startswith((".", "_")):
            continue
        skill_md = directory / "SKILL.md"
        rel_dir = f"{root_rel}/{directory.name}"
        if not skill_md.is_file():
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "SKILL_FILE_MISSING",
                    f"Skill directory is missing SKILL.md: {rel_dir}",
                    path=rel_dir,
                    hint="Add SKILL.md with name and description frontmatter.",
                )
            )
        else:
            rel_md = rel(root, skill_md)
            try:
                doc = parse_document(read_text_exact(skill_md))
            except FrontmatterError as exc:
                findings.append(
                    finding(
                        CATEGORY,
                        "error",
                        "SKILL_FRONTMATTER_INVALID",
                        f"Invalid SKILL.md frontmatter in {rel_md}: {exc}",
                        path=rel_md,
                        hint="Fix the YAML frontmatter.",
                    )
                )
            else:
                if not doc.has_frontmatter or not doc.meta:
                    findings.append(
                        finding(
                            CATEGORY,
                            "error",
                            "SKILL_FRONTMATTER_MISSING",
                            f"Skill has no frontmatter: {rel_md}",
                            path=rel_md,
                            hint="Add name and description frontmatter.",
                        )
                    )
                else:
                    meta = doc.meta
                    name_value = meta.get("name")
                    description_value = meta.get("description")
                    if not isinstance(name_value, str) or not name_value.strip():
                        findings.append(
                            finding(
                                CATEGORY,
                                "error",
                                "SKILL_FRONTMATTER_INVALID",
                                f"Skill frontmatter is missing a valid `name`: {rel_md}",
                                path=rel_md,
                                hint="Set name to the kebab-case skill directory name.",
                            )
                        )
                    else:
                        name = name_value.strip()
                        if not _NAME_RE.match(name):
                            findings.append(
                                finding(
                                    CATEGORY,
                                    "error",
                                    "SKILL_NAME_INVALID",
                                    f"Skill name `{name}` is not kebab-case: {rel_md}",
                                    path=rel_md,
                                    hint="Use lowercase letters, digits, and hyphens.",
                                )
                            )
                        if name != directory.name:
                            findings.append(
                                finding(
                                    CATEGORY,
                                    "error",
                                    "SKILL_NAME_MISMATCH",
                                    f"Skill name `{name}` does not match directory `{directory.name}`.",
                                    path=rel_md,
                                    hint="Rename the directory or update frontmatter name so they match.",
                                )
                            )
                        if name in declared_names:
                            findings.append(
                                finding(
                                    CATEGORY,
                                    "error",
                                    "SKILL_DUPLICATE_NAME",
                                    f"Duplicate skill name `{name}` within {root_rel}: {rel_md} and {rel(root, declared_names[name])}.",
                                    path=rel_md,
                                    hint="Skill names must be unique within a root.",
                                )
                            )
                        else:
                            declared_names[name] = skill_md
                    if not isinstance(description_value, str) or not description_value.strip():
                        findings.append(
                            finding(
                                CATEGORY,
                                "error",
                                "SKILL_FRONTMATTER_INVALID",
                                f"Skill frontmatter is missing a valid `description`: {rel_md}",
                                path=rel_md,
                                hint="Add a concise description of when and how to use the skill.",
                            )
                        )
                    else:
                        description = description_value.strip()
                        if len(description) < 20 or len(description) > 1024:
                            findings.append(
                                finding(
                                    CATEGORY,
                                    "warning",
                                    "SKILL_DESCRIPTION_LENGTH",
                                    f"Skill description length is {len(description)} characters (advisory range 20-1024): {rel_md}",
                                    path=rel_md,
                                    hint="Keep the description concise but informative.",
                                )
                            )
        for path in sorted(directory.rglob("*.md")):
            if not path.is_file() or path.name.startswith((".", "_")):
                continue
            text = read_text_exact(path)
            findings.extend(
                check_relative_links(
                    root,
                    path,
                    text,
                    CATEGORY,
                    code="SKILL_BROKEN_LINK",
                )
            )


def validate(ctx: CheckContext) -> list[Finding]:
    foundation = ctx.foundation
    if foundation is None:
        return []
    findings: list[Finding] = []
    roots = foundation.adapters.skills.roots
    for root_rel in sorted({item for item in (roots.agents, roots.claude) if item}):
        _scan_root(ctx.root, root_rel, findings)
    return findings
