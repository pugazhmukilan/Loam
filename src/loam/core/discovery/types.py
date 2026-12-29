from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

Confidence = Literal["high", "medium", "low"]


class ManifestFinding(BaseModel):
    path: str
    ecosystem: str
    name: str | None = None
    description: str | None = None


class EcosystemFinding(BaseModel):
    id: str
    confidence: Confidence
    evidence: list[str] = Field(default_factory=list)


class PathFindings(BaseModel):
    source: list[str] = Field(default_factory=list)
    tests: list[str] = Field(default_factory=list)
    docs: list[str] = Field(default_factory=list)


class ConfigEvidence(BaseModel):
    formatter: list[str] = Field(default_factory=list)
    linter: list[str] = Field(default_factory=list)
    typechecker: list[str] = Field(default_factory=list)
    ci: list[str] = Field(default_factory=list)
    editorconfig: bool = False


class ScriptCandidate(BaseModel):
    name: str
    command: str
    source: str
    suggested_level: str | None = None


class GitInfo(BaseModel):
    is_repo: bool
    branch: str | None = None


class Fact(BaseModel):
    key: str
    value: str
    source: str
    confidence: Confidence


class DiscoveryResult(BaseModel):
    project_name: str
    description: str | None = None
    manifests: list[ManifestFinding] = Field(default_factory=list)
    ecosystems: list[EcosystemFinding] = Field(default_factory=list)
    paths: PathFindings = Field(default_factory=PathFindings)
    config_evidence: ConfigEvidence = Field(default_factory=ConfigEvidence)
    scripts: list[ScriptCandidate] = Field(default_factory=list)
    git: GitInfo = Field(default_factory=lambda: GitInfo(is_repo=False))
    existing_agent_files: list[str] = Field(default_factory=list)
    existing_docs: list[str] = Field(default_factory=list)
    pending: list[str] = Field(default_factory=list)
    facts: list[Fact] = Field(default_factory=list)
    confidence: Confidence = "low"
    has_structure: bool = False
