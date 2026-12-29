from __future__ import annotations

from loam.core import layout
from loam.core.check.types import CheckContext, Finding
from loam.core.check.validators.common import check_relative_links, finding, read_if_file, rel
from loam.core.errors import FrontmatterError
from loam.core.fs.safe_write import read_text_exact
from loam.core.markdown.frontmatter import parse_document
from loam.core.paths import foundation_path

CATEGORY = "workflows"


def validate(ctx: CheckContext) -> list[Finding]:
    root = ctx.root
    findings: list[Finding] = []
    workflows_dir = foundation_path(root, layout.WORKFLOWS_DIR)
    if not workflows_dir.is_dir():
        return findings
    foundation = ctx.foundation
    skill_roots: list[str] = []
    if foundation is not None:
        roots = foundation.adapters.skills.roots
        skill_roots = sorted({item for item in (roots.agents, roots.claude) if item})
    seen_names: dict[str, str] = {}

    for path in sorted(workflows_dir.glob("*.md")):
        if not path.is_file() or path.name.startswith(("_", ".")):
            continue
        rel_path = rel(root, path)
        try:
            doc = parse_document(read_text_exact(path))
        except FrontmatterError as exc:
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "WORKFLOW_FRONTMATTER_INVALID",
                    f"Invalid workflow frontmatter in {rel_path}: {exc}",
                    path=rel_path,
                    hint="Fix the YAML frontmatter.",
                )
            )
            continue
        if not doc.has_frontmatter or not doc.meta:
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "WORKFLOW_FRONTMATTER_MISSING",
                    f"Workflow has no frontmatter: {rel_path}",
                    path=rel_path,
                    hint="Add name and description frontmatter.",
                )
            )
            continue
        meta = doc.meta
        name_value = meta.get("name")
        description_value = meta.get("description")
        workflow_name = ""
        if not isinstance(name_value, str) or not name_value.strip():
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "WORKFLOW_FRONTMATTER_INVALID",
                    f"Workflow frontmatter is missing a valid `name`: {rel_path}",
                    path=rel_path,
                )
            )
        else:
            workflow_name = name_value.strip()
            if workflow_name in seen_names:
                findings.append(
                    finding(
                        CATEGORY,
                        "error",
                        "WORKFLOW_DUPLICATE_NAME",
                        f"Duplicate workflow name `{workflow_name}` in {rel_path} and {seen_names[workflow_name]}.",
                        path=rel_path,
                        hint="Workflow names must be unique.",
                    )
                )
            else:
                seen_names[workflow_name] = rel_path
        if not isinstance(description_value, str) or not description_value.strip():
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "WORKFLOW_FRONTMATTER_INVALID",
                    f"Workflow frontmatter is missing a valid `description`: {rel_path}",
                    path=rel_path,
                    hint="Describe what the workflow accomplishes.",
                )
            )
        when_to_use = meta.get("whenToUse")
        if not isinstance(when_to_use, str) or not when_to_use.strip():
            findings.append(
                finding(
                    CATEGORY,
                    "warning",
                    "WORKFLOW_MISSING_WHEN_TO_USE",
                    f"Workflow `{workflow_name or path.stem}` is missing `whenToUse`.",
                    path=rel_path,
                    hint="Add a whenToUse sentence to the frontmatter.",
                )
            )
        skills_value = meta.get("skills", [])
        if skills_value is None:
            skills_value = []
        if not isinstance(skills_value, list) or not all(
            isinstance(item, str) for item in skills_value
        ):
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "WORKFLOW_FRONTMATTER_INVALID",
                    f"Workflow `skills` must be a list of skill names: {rel_path}",
                    path=rel_path,
                )
            )
            skills_value = []
        for skill_name in skills_value:
            if not skill_name.strip():
                continue
            for root_rel in skill_roots:
                if not (root / root_rel / skill_name / "SKILL.md").is_file():
                    findings.append(
                        finding(
                            CATEGORY,
                            "error",
                            "WORKFLOW_MISSING_SKILL",
                            f"{workflow_name or path.stem} workflow references a missing skill: {skill_name}",
                            path=rel_path,
                            hint=(
                                "Add the skill to both skill roots (then run loam sync) or "
                                f"update workflows/{path.name}"
                            ),
                        )
                    )
                    break
        findings.extend(
            check_relative_links(
                root,
                path,
                read_if_file(path) or "",
                CATEGORY,
                code="WORKFLOW_BROKEN_LINK",
            )
        )
    return findings
