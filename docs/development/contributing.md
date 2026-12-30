---
title: Contributing
description: Checks to run, and the boundary between the CLI, docs, and the website.
---

# Contributing

Keep the three repository concerns separate.

| Change | Edit | Leave alone |
| --- | --- | --- |
| CLI behavior | `src/loam/` and `tests/` | `website/` and `docs/` unless the user-facing behavior changed |
| Documentation content | `docs/*.md` and, when navigation changes, `docs/docs.json` | React components |
| Documentation presentation | `website/` | Markdown wording, unless a link or heading was wrong |

A documentation change should not require a Python change. A CLI change should not require a React change. If a command's behavior changes, update the matching page under `docs/cli/` in the same change so the site does not drift from the tool.

## Before submitting CLI work

```bash
uv run pytest
uv run mypy src
uv run ruff check src tests
```

Add or update tests in `tests/` for command behavior. Prefer the existing CLI test style over a new harness.

## Before submitting documentation work

```bash
pnpm --dir website run docs:check
```

The check fails when `docs.json` and the Markdown files disagree, when a page is missing frontmatter, when an internal link does not resolve, or when a Markdown file is not referenced. The website build runs this check.

## Writing docs

- One Markdown file is one page.
- Put the page title and a one-sentence description in YAML frontmatter.
- Use a single H1, then H2 and H3 headings. Do not skip a level.
- Use fenced code blocks for commands.
- Link to other pages with relative links such as `./verify` or `../cli/task`.
- Do not add HTML or CSS to control layout.

The navigation label in `docs.json` and the frontmatter `title` must match.

## Related documentation

- [Development Setup](./development-setup)
- [Documentation Site](./documentation-site)
- [CLI Overview](../cli/overview)
