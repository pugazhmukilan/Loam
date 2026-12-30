---
title: Documentation Site
description: How the React documentation site loads Markdown and navigation without owning the content.
---

# Documentation Site

The site in `website/` is a static React application. It renders the Markdown in `docs/` and the navigation in `docs/docs.json`. It is not a CMS, and it does not generate the CLI's project foundation.

Markdown defines the content. JSON defines the navigation. React defines the presentation.

## Run it

```bash
pnpm --dir website install
pnpm --dir website dev
pnpm --dir website run docs:check
pnpm --dir website build
pnpm --dir website preview
```

The dev server loads `docs/` from the repository root. Editing a Markdown file or `docs.json` reloads the site. A production build copies the content into the static bundle, so publishing a content change means building and deploying `website/dist` again.

`pnpm --dir website build` runs the documentation check and the TypeScript check before Vite builds. The build also copies `index.html` to `404.html` so static hosts that serve `404.html` for unknown paths can still open a documentation URL directly.

## Add a page

1. Create `docs/<section>/<page>.md` with `title` and `description` frontmatter, one H1, and H2 or H3 sections.
2. Add a `{ "title", "path" }` entry to the matching section in `docs/docs.json`. The `path` is the file path without `.md`, for example `cli/init`.
3. Link related pages with relative Markdown links.
4. Run `pnpm --dir website run docs:check`.

No React component needs to change. Removing a page is the reverse: delete the JSON entry, delete or redirect the file, and fix links that pointed at it. Reorder sections by editing `docs.json`.

`defaultPage` is the document opened for `/docs` when the URL does not name a page.

## What the check enforces

- `docs.json` is valid and every page path is unique.
- Every configured path has a Markdown file inside `docs/`.
- Paths stay inside `docs/` and use the form `section/page`.
- The default page exists.
- Frontmatter title matches the navigation title, and a description is present.
- The page has one H1 and does not skip heading levels.
- Internal documentation links resolve to a configured page.
- Markdown files that are not listed are reported, unless added to the optional `allowUnreferenced` array in `docs.json`.

## Routes

`/` is the home page. `/docs` redirects to the default page. `/docs/<path>` matches the `path` field, for example `/docs/cli/verify`. Unknown URLs use the not-found page.

## Related documentation

- [Contributing](./contributing)
- [Introduction](../getting-started/introduction)
