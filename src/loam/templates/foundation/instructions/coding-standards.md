# Coding Standards

## Read Before Writing

Inspect neighboring code, tests, and configuration for the area being changed. Match the project's actual conventions recorded in [project conventions](../context/conventions.md). When local patterns are unclear, ask instead of inventing a style.

## Names and Structure

Use descriptive names that reflect domain meaning. Keep modules focused on one responsibility and mirror the existing directory structure. Avoid new abstractions until a second real use case exists.

## Change Discipline

- Keep diffs minimal and scoped to the task.
- Preserve public interfaces unless the task explicitly changes them.
- Match local error-handling patterns; do not swallow failures silently.
- Add comments only where intent or constraints are not obvious from the code.
- Avoid dead code, commented-out blocks, and unused imports.

## Error Handling

Handle anticipated failures explicitly and propagate unexpected errors with enough context to diagnose them. Never hide exceptions to make output look clean.

## Dependencies

Prefer the existing stack. Adding or upgrading a dependency requires a task note explaining the need, license/security considerations, and verification.

## Project Specifics

Language, framework, formatting, and linting rules live in [project conventions](../context/conventions.md) and verified tool configuration. This document defines the baseline for every change.
