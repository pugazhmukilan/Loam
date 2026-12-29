from __future__ import annotations

from loam.core import layout
from loam.core.adapters import registry
from loam.core.check.types import CheckContext, Finding
from loam.core.check.validators.common import check_references, finding, read_if_file

CATEGORY = "instruction-references"

REQUIRED_FOUNDATION_REFS = (
    "instructions/",
    "context/",
    "state/",
    "tasks/",
    "features/",
    "workflows/",
    "verification/",
)


def validate(ctx: CheckContext) -> list[Finding]:
    root = ctx.root
    findings: list[Finding] = []
    agents_file = root / layout.AGENTS_FILE
    agents_text = read_if_file(agents_file)
    if agents_text is not None:
        required = [f"{layout.FOUNDATION_DIR}/{item}" for item in REQUIRED_FOUNDATION_REFS]
        enabled = ctx.foundation.adapters.enabled if ctx.foundation is not None else list(registry.ALL_AGENTS)
        for rel_root in registry.enabled_skill_roots(enabled).values():
            required.append(rel_root + "/")
        for ref in required:
            if ref not in agents_text:
                findings.append(
                    finding(
                        CATEGORY,
                        "error",
                        "INSTRUCTION_REQUIRED_REF",
                        f"AGENTS.md does not reference required foundation path: {ref}",
                        path=layout.AGENTS_FILE,
                        hint=f"Add a reference to `{ref}` in AGENTS.md.",
                    )
                )
        findings.extend(check_references(root, agents_file, agents_text, CATEGORY))

    instructions_dir = root / layout.FOUNDATION_DIR / layout.INSTRUCTIONS_DIR
    if instructions_dir.is_dir():
        for path in sorted(instructions_dir.glob("*.md")):
            if not path.is_file() or path.name.startswith(("_", ".")):
                continue
            text = read_if_file(path)
            if text is not None:
                findings.extend(check_references(root, path, text, CATEGORY))
    return findings
