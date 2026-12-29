# Engineering Principles

These principles govern all engineering work in `{{ project.name }}`.

## Correctness First

Deliver behavior that satisfies the stated requirement and acceptance criteria. Prefer a small correct change over a broad clever one. Verify assumptions against repository evidence before acting on them.

## Simplicity and Minimal Change

Choose the simplest design that fits existing patterns. Touch only files required by the task. Do not bundle refactoring, formatting sweeps, or unrelated cleanup into functional changes.

## Consistency With Existing Patterns

Follow the structures, naming, error handling, and test patterns already present. When existing patterns conflict with written conventions, report the conflict instead of silently choosing a side.

## Explicit Reasoning and Honest Uncertainty

Explain non-obvious decisions and link them to evidence. Mark unknowns as pending investigation. Never fabricate APIs, commands, behaviors, or test results.

## Incremental Maintainability

Leave the codebase easier to understand than you found it through small, coherent changes. Record durable decisions and update affected documentation as part of the same task.

## Verifiability

Every behavior change needs a way to demonstrate it works. Define acceptance criteria before implementation and capture verification evidence before claiming completion.

## Developer Control

The developer decides scope and risk. Ask before destructive operations, public contract changes, dependency additions, or architectural shifts. Follow [documentation rules](documentation-rules.md) and [verification rules](verification-rules.md) when updating knowledge or evidence.
