from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from loam.core import layout


class LayoutConfig(BaseModel):
    root: str = layout.FOUNDATION_DIR
    agentsFile: str = layout.AGENTS_FILE


class FoundationInfo(BaseModel):
    name: str = "loam"
    version: str = "0.1.0"
    initializedAt: str
    updatedAt: str
    layout: LayoutConfig = Field(default_factory=LayoutConfig)


class TaskSettings(BaseModel):
    idPrefix: str = "TASK"
    idPadding: int = 3


class FeatureSettings(BaseModel):
    idPrefix: str = "FEAT"
    idPadding: int = 3


class OutputSettings(BaseModel):
    color: str = "auto"


class Settings(BaseModel):
    task: TaskSettings = Field(default_factory=TaskSettings)
    features: FeatureSettings = Field(default_factory=FeatureSettings)
    output: OutputSettings = Field(default_factory=OutputSettings)


class AdapterEntrypoint(BaseModel):
    agent: str
    path: str
    kind: str = "managed-block"


class SkillRoots(BaseModel):
    agents: str | None = None
    claude: str | None = None


class SyncedSkill(BaseModel):
    name: str
    agentsSha: str | None = None
    claudeSha: str | None = None


class AdapterSkills(BaseModel):
    roots: SkillRoots = Field(default_factory=SkillRoots)
    synced: list[SyncedSkill] = Field(default_factory=list)


class AdaptersConfig(BaseModel):
    enabled: list[str] = Field(default_factory=list)
    entrypoints: list[AdapterEntrypoint] = Field(default_factory=list)
    skills: AdapterSkills = Field(default_factory=AdapterSkills)


class AssetRecord(BaseModel):
    path: str
    assetId: str
    editPolicy: str
    sha256: str


class FoundationConfig(BaseModel):
    schemaVersion: int = layout.SCHEMA_VERSION
    foundation: FoundationInfo
    adapters: AdaptersConfig = Field(default_factory=AdaptersConfig)
    modules: list[str] = Field(default_factory=lambda: list(layout.MODULES))
    settings: Settings = Field(default_factory=Settings)
    assets: list[AssetRecord] = Field(default_factory=list)


class ProjectInfo(BaseModel):
    name: str
    description: str | None = None


class ProjectPaths(BaseModel):
    manifests: list[str] = Field(default_factory=list)
    source: list[str] = Field(default_factory=list)
    tests: list[str] = Field(default_factory=list)
    docs: list[str] = Field(default_factory=list)


class DiscoveryStatus(BaseModel):
    status: str = "partial"
    confidence: str = "medium"
    completedAt: str


class ProjectVerification(BaseModel):
    configured: bool = False


class ProjectConfig(BaseModel):
    schemaVersion: int = layout.SCHEMA_VERSION
    project: ProjectInfo
    paths: ProjectPaths = Field(default_factory=ProjectPaths)
    discovery: DiscoveryStatus
    verification: ProjectVerification = Field(default_factory=ProjectVerification)


class ChecksDefaults(BaseModel):
    timeoutMs: int = 300000


class CheckItem(BaseModel):
    id: str
    name: str
    level: str
    description: str = ""
    command: str
    enabled: bool = True
    appliesTo: list[str] = Field(default_factory=list)
    cwd: str = "."
    timeoutMs: int | None = None


class ChecksConfig(BaseModel):
    schemaVersion: int = layout.SCHEMA_VERSION
    defaults: ChecksDefaults = Field(default_factory=ChecksDefaults)
    checks: list[CheckItem] = Field(default_factory=list)


def model_to_dict(model: BaseModel) -> dict[str, Any]:
    return model.model_dump(exclude_none=True)
