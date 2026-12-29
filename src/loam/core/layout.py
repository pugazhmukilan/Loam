from __future__ import annotations

FOUNDATION_DIR = ".loam"
CONFIG_DIR = "config"
FOUNDATION_FILE = f"{CONFIG_DIR}/foundation.yaml"
PROJECT_FILE = f"{CONFIG_DIR}/project.yaml"

AGENTS_FILE = "AGENTS.md"
CLAUDE_FILE = "CLAUDE.md"
COPILOT_FILE = ".github/copilot-instructions.md"

INSTRUCTIONS_DIR = "instructions"
CONTEXT_DIR = "context"
CONTEXT_DECISIONS_DIR = f"{CONTEXT_DIR}/decisions"
STATE_DIR = "state"
STATE_HANDOFFS_DIR = f"{STATE_DIR}/handoffs"
TASKS_DIR = "tasks"
TASK_TEMPLATES_DIR = f"{TASKS_DIR}/templates"
TASK_DEFAULT_TEMPLATE = f"{TASK_TEMPLATES_DIR}/task-default.md"
TASK_LIGHT_TEMPLATE = f"{TASK_TEMPLATES_DIR}/task-light.md"
FEATURES_DIR = "features"
FEATURE_INDEX = f"{FEATURES_DIR}/feature-index.md"
FEATURE_MAPS_DIR = f"{FEATURES_DIR}/maps"
FEATURE_MAP_TEMPLATE = f"{FEATURE_MAPS_DIR}/_template.md"
WORKFLOWS_DIR = "workflows"
VERIFICATION_DIR = "verification"
VERIFICATION_STRATEGY = f"{VERIFICATION_DIR}/strategy.md"
CHECKS_FILE = f"{VERIFICATION_DIR}/checks.yaml"
VERIFY_REPORTS_DIR = f"{VERIFICATION_DIR}/reports"
DOCUMENTATION_DIR = "documentation"
DOCUMENTATION_INDEX = f"{DOCUMENTATION_DIR}/documentation-index.md"
CHANGELOG_FILE = f"{DOCUMENTATION_DIR}/changelog.md"
MAINTENANCE_LOG_FILE = f"{DOCUMENTATION_DIR}/maintenance-log.md"
TOOLS_DIR = "tools"
REPORTS_DIR = "reports"
INIT_REPORTS_DIR = f"{REPORTS_DIR}/initialization"
VALIDATION_REPORTS_DIR = f"{REPORTS_DIR}/validation"
MAINTENANCE_REPORTS_DIR = f"{REPORTS_DIR}/maintenance"

TASK_DIRS = ("backlog", "active", "completed")
TASK_STATUSES = ("backlog", "active", "blocked", "completed")
TASK_PRIORITIES = ("low", "medium", "high", "critical")
TASK_FIELDS = ("id", "title", "status", "priority", "created", "updated")
TASK_TEMPLATES = ("default", "light")
TASK_SECTIONS_DEFAULT = (
    "Requirement",
    "Expected Outcome",
    "Scope",
    "Relevant Context",
    "Clarifications & Approved Assumptions",
    "Dependencies",
    "Implementation Plan",
    "Acceptance Criteria",
    "Verification Plan",
    "Documentation Impact",
    "Execution Record",
    "Verification Evidence",
    "Completion & Handoff",
)
TASK_SECTIONS_LIGHT = (
    "Requirement",
    "Acceptance Criteria",
    "Verification Plan",
    "Execution Record",
)
TASK_REQUIRED_SECTIONS = ("Acceptance Criteria", "Verification Evidence")

CONTEXT_DOCS = (
    "project-overview.md",
    "architecture.md",
    "conventions.md",
    "constraints.md",
    "glossary.md",
)

INSTRUCTIONS_FILES = (
    "engineering-principles.md",
    "coding-standards.md",
    "security-standards.md",
    "architecture-rules.md",
    "documentation-rules.md",
    "verification-rules.md",
)

WORKFLOW_FILES = (
    "start-session.md",
    "create-task.md",
    "implement-feature.md",
    "fix-bug.md",
    "review-code.md",
    "verify-changes.md",
    "update-documentation.md",
    "complete-task.md",
    "session-handoff.md",
)

SKILL_NAMES = (
    "project-discovery",
    "task-planning",
    "implementation",
    "debugging",
    "code-review",
    "testing",
    "verification",
    "refactoring",
    "documentation-maintenance",
    "project-maintenance",
    "session-management",
)

SKILLS_TEMPLATE_ROOT_FILES = (
    "SKILL.md",
    "references",
    "templates",
)

AGENTS_SKILLS_ROOT = ".agents/skills"
CLAUDE_SKILLS_ROOT = ".claude/skills"
SKILL_ROOTS = {
    "agents": AGENTS_SKILLS_ROOT,
    "claude": CLAUDE_SKILLS_ROOT,
}

MANAGED_BEGIN = "<!-- loam:begin -->"
MANAGED_END = "<!-- loam:end -->"

MODULES = (
    "entry",
    "instructions",
    "context",
    "state",
    "tasks",
    "features",
    "skills",
    "workflows",
    "verification",
    "documentation",
    "tools",
    "reports",
)

CHECK_LEVELS = (
    "static-analysis",
    "formatting",
    "linting",
    "type-checking",
    "unit-testing",
    "integration-testing",
    "runtime-testing",
    "e2e-testing",
    "regression-testing",
    "architecture-validation",
)

FEATURE_STATUSES = ("draft", "current", "needs-update", "deprecated")
CONTEXT_STATUSES = ("pending", "partial", "complete")
CONFIDENCES = ("low", "medium", "high")

SCHEMA_VERSION = 1
