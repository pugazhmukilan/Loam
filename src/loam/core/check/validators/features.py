from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from loam.core import layout
from loam.core.check.types import CheckContext, Finding
from loam.core.check.validators.common import finding, rel
from loam.core.config.schema import FoundationConfig
from loam.core.errors import FrontmatterError
from loam.core.fs.safe_write import read_text_exact
from loam.core.markdown.frontmatter import parse_document
from loam.core.paths import foundation_path

CATEGORY = "feature-maps"
_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
_MD_TOKEN_RE = re.compile(r"`?([A-Za-z0-9_./-]+\.md)`?")


@dataclass
class IndexEntry:
    id: str
    name: str
    status: str
    target: str | None
    line: int
    raw_target: str | None


def feature_index_entries(
    root: Path, foundation: FoundationConfig | None
) -> list[IndexEntry]:
    prefix = (
        foundation.settings.features.idPrefix if foundation is not None else "FEAT"
    )
    index_path = foundation_path(root, layout.FEATURE_INDEX)
    if not index_path.is_file():
        return []
    id_re = re.compile(rf"\b{re.escape(prefix)}-\d+\b", re.IGNORECASE)
    entries: list[IndexEntry] = []
    for line_number, line in enumerate(
        read_text_exact(index_path).splitlines(), start=1
    ):
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if not cells:
            continue
        first = cells[0]
        match = id_re.search(first)
        if not match:
            continue
        entry_id = match.group(0).upper()
        name = cells[1].strip("`* ") if len(cells) > 1 else ""
        status = cells[2].strip("`* ") if len(cells) > 2 else ""
        raw_target: str | None = None
        if len(cells) > 3 and cells[3]:
            map_cell = cells[3]
            link = _LINK_RE.search(map_cell)
            if link:
                raw_target = link.group(1).strip()
            else:
                token = _MD_TOKEN_RE.search(map_cell)
                if token:
                    raw_target = token.group(1).strip()
                elif map_cell.strip("`* "):
                    raw_target = map_cell.strip("`* ")
        if raw_target is None:
            link = _LINK_RE.search(stripped)
            if link:
                raw_target = link.group(1).strip()
        target: str | None = None
        if raw_target is not None:
            cleaned = raw_target.split("#", 1)[0].strip()
            features_dir = foundation_path(root, layout.FEATURES_DIR)
            if "/" not in cleaned and not cleaned.endswith(".md"):
                cleaned = f"maps/{cleaned}.md"
            target = (features_dir / cleaned).resolve().as_posix()
        entries.append(
            IndexEntry(
                id=entry_id,
                name=name,
                status=status,
                target=target,
                line=line_number,
                raw_target=raw_target,
            )
        )
    return entries


def validate(ctx: CheckContext) -> list[Finding]:
    root = ctx.root
    findings: list[Finding] = []
    foundation = ctx.foundation
    features_dir = foundation_path(root, layout.FEATURES_DIR)
    maps_dir = foundation_path(root, layout.FEATURE_MAPS_DIR)
    index_path = foundation_path(root, layout.FEATURE_INDEX)

    entries = feature_index_entries(root, foundation)
    index_by_id: dict[str, IndexEntry] = {}
    seen_index: set[str] = set()
    for entry in entries:
        if entry.id in seen_index:
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "FEATURE_INDEX_DUPLICATE_ID",
                    f"Duplicate feature ID in feature-index.md: {entry.id}",
                    path=rel(root, index_path),
                    hint="Each feature ID must appear once in the index.",
                )
            )
        seen_index.add(entry.id)
        index_by_id[entry.id] = entry

    maps_by_id: dict[str, Path] = {}
    map_meta: dict[str, dict[str, object]] = {}
    seen_map_ids: dict[str, Path] = {}
    if maps_dir.is_dir():
        for path in sorted(maps_dir.glob("*.md")):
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
                        "FEATURE_FRONTMATTER_INVALID",
                        f"Invalid frontmatter in feature map {rel_path}: {exc}",
                        path=rel_path,
                        hint="Fix the YAML frontmatter.",
                    )
                )
                maps_by_id.setdefault(path.stem.upper(), path)
                continue
            if not doc.has_frontmatter or not doc.meta:
                findings.append(
                    finding(
                        CATEGORY,
                        "error",
                        "FEATURE_FRONTMATTER_MISSING",
                        f"Feature map has no frontmatter: {rel_path}",
                        path=rel_path,
                        hint="Add required id, name, status, and updated frontmatter.",
                    )
                )
                maps_by_id.setdefault(path.stem.upper(), path)
                continue
            meta = dict(doc.meta)
            map_id_raw = meta.get("id")
            map_id = str(map_id_raw).strip().upper() if map_id_raw is not None else ""
            if not map_id:
                findings.append(
                    finding(
                        CATEGORY,
                        "error",
                        "FEATURE_FRONTMATTER_INVALID",
                        f"Feature map frontmatter is missing required field `id`: {rel_path}",
                        path=rel_path,
                    )
                )
                map_id = path.stem.upper()
            if map_id in seen_map_ids:
                findings.append(
                    finding(
                        CATEGORY,
                        "error",
                        "FEATURE_DUPLICATE_ID",
                        f"Duplicate feature ID `{map_id}` in {rel_path} and {rel(root, seen_map_ids[map_id])}.",
                        path=rel_path,
                        hint="Feature IDs must be unique across maps.",
                    )
                )
            else:
                seen_map_ids[map_id] = path
            maps_by_id[map_id] = path
            map_meta[map_id] = meta

            for field_name in ("name", "status", "updated"):
                value = meta.get(field_name)
                if value is None or (isinstance(value, str) and not value.strip()):
                    findings.append(
                        finding(
                            CATEGORY,
                            "error",
                            "FEATURE_FRONTMATTER_INVALID",
                            f"Feature map frontmatter is missing required field `{field_name}`: {rel_path}",
                            path=rel_path,
                            hint="Required fields: id, name, status, updated.",
                        )
                    )
            status_value = str(meta.get("status", "")).strip()
            if status_value and status_value not in layout.FEATURE_STATUSES:
                findings.append(
                    finding(
                        CATEGORY,
                        "error",
                        "FEATURE_STATUS_INVALID",
                        f"Invalid status `{status_value}` in feature map {rel_path}.",
                        path=rel_path,
                        hint="Use draft, current, needs-update, or deprecated.",
                    )
                )
            if status_value == "needs-update":
                findings.append(
                    finding(
                        CATEGORY,
                        "warning",
                        "FEATURE_NEEDS_UPDATE",
                        f"Feature map `{map_id}` is marked needs-update ({rel_path}).",
                        path=rel_path,
                        hint="Review the feature map and update its content and status.",
                    )
                )
            if path.stem.upper() != map_id:
                findings.append(
                    finding(
                        CATEGORY,
                        "error",
                        "FEATURE_ID_FILENAME_MISMATCH",
                        f"Feature map id `{map_id}` does not match filename `{path.name}`.",
                        path=rel_path,
                        hint="Name the map file FEAT-NNN.md matching frontmatter id.",
                    )
                )
            for field_name in ("files", "components"):
                values = meta.get(field_name, [])
                if values is None:
                    continue
                if not isinstance(values, list):
                    findings.append(
                        finding(
                            CATEGORY,
                            "error",
                            "FEATURE_FRONTMATTER_INVALID",
                            f"Feature map field `{field_name}` must be a list: {rel_path}",
                            path=rel_path,
                        )
                    )
                    continue
                for item in values:
                    referenced_path = str(item).strip()
                    if not referenced_path:
                        continue
                    if not (root / referenced_path).exists():
                        findings.append(
                            finding(
                                CATEGORY,
                                "warning",
                                "FEATURE_PATH_MISSING",
                                f"Feature map `{map_id}` references missing path `{referenced_path}`.",
                                path=rel_path,
                                hint="Update or remove the stale path.",
                            )
                        )

    for index_entry in entries:
        map_path = maps_by_id.get(index_entry.id)
        if map_path is None:
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "FEATURE_INDEX_MISSING_MAP",
                    f"Feature index entry {index_entry.id} has no map file.",
                    path=rel(root, index_path),
                    hint=f"Create maps/{index_entry.id}.md or remove the index row.",
                )
            )
            continue
        if index_entry.target is not None:
            target_path = Path(index_entry.target)
            if target_path.resolve() != map_path.resolve():
                if target_path.exists():
                    findings.append(
                        finding(
                            CATEGORY,
                            "error",
                            "FEATURE_INDEX_PATH_MISMATCH",
                            f"Feature index entry {index_entry.id} points to {index_entry.raw_target}, but its map is at {rel(root, map_path)}.",
                            path=rel(root, index_path),
                            hint="Point the index row at the map file matching the feature ID.",
                        )
                    )
                else:
                    findings.append(
                        finding(
                            CATEGORY,
                            "error",
                            "FEATURE_INDEX_PATH_MISMATCH",
                            f"Feature index entry {index_entry.id} points to missing map path `{index_entry.raw_target}`.",
                            path=rel(root, index_path),
                            hint=f"Point the Map column at maps/{index_entry.id}.md.",
                        )
                    )
        else:
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "FEATURE_INDEX_PATH_MISMATCH",
                    f"Feature index entry {index_entry.id} does not link to a map file.",
                    path=rel(root, index_path),
                    hint=f"Point the Map column at maps/{index_entry.id}.md.",
                )
            )
    for map_id, map_path in sorted(maps_by_id.items()):
        if map_id not in index_by_id:
            findings.append(
                finding(
                    CATEGORY,
                    "error",
                    "FEATURE_MAP_NOT_INDEXED",
                    f"Feature map {map_id} is missing from feature-index.md.",
                    path=rel(root, map_path),
                    hint="Add a matching row to features/feature-index.md.",
                )
            )
    if not features_dir.is_dir():
        findings.append(
            finding(
                CATEGORY,
                "error",
                "FEATURE_DIR_MISSING",
                "Features directory is missing.",
                path=rel(root, features_dir),
                hint="Run `loam init` to restore the foundation structure.",
            )
        )
    return findings
