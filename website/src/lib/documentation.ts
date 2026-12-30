import { parseMarkdown, toPlainText, type Heading, type ParsedMarkdown } from './markdown'
import { findPage, getFlatPages, getNavigation, type FlatPage } from './navigation'

const markdownFiles = import.meta.glob('../../../docs/**/*.md', {
  query: '?raw',
  import: 'default',
  eager: true,
})

export interface LoadedDocument {
  path: string
  navTitle: string
  sectionTitle: string
  title: string
  description: string
  body: string
  headings: Heading[]
  plainText: string
}

function loadFileMap(): Map<string, string> {
  const files = new Map<string, string>()
  for (const [filePath, contents] of Object.entries(markdownFiles)) {
    if (typeof contents !== 'string') continue
    const normalized = filePath.replace(/\\/g, '/')
    const match = normalized.match(/\/docs\/(.+)\.md$/)
    if (match?.[1]) files.set(match[1], contents)
  }
  return files
}

const fileMap = loadFileMap()
const parsedFiles = new Map<string, ParsedMarkdown>()

function readParsed(path: string): ParsedMarkdown | undefined {
  const raw = fileMap.get(path)
  if (raw === undefined) return undefined
  const cached = parsedFiles.get(path)
  if (cached) return cached
  const parsed = parseMarkdown(raw)
  parsedFiles.set(path, parsed)
  return parsed
}

function collectProblems(): string[] {
  const { config, problems } = getNavigation()
  const next = [...problems]
  const configured = new Set<string>()

  for (const page of getFlatPages(config)) {
    configured.add(page.path)
    const parsed = readParsed(page.path)
    if (!parsed) {
      next.push(`Missing Markdown file docs/${page.path}.md.`)
      continue
    }
    if (parsed.frontmatterError) next.push(`${page.path}: ${parsed.frontmatterError}`)
    if (!parsed.title) next.push(`${page.path}: frontmatter title is required.`)
    else if (parsed.title !== page.title) {
      next.push(
        `${page.path}: frontmatter title "${parsed.title}" does not match navigation title "${page.title}".`,
      )
    }
    if (!parsed.description) next.push(`${page.path}: frontmatter description is required.`)

    const h1Count = parsed.headings.filter((heading) => heading.level === 1).length
    if (h1Count !== 1) next.push(`${page.path}: expected exactly one H1, found ${h1Count}.`)
    let previousLevel = 0
    for (const heading of parsed.headings) {
      if (previousLevel > 0 && heading.level > previousLevel + 1) {
        next.push(`${page.path}: heading "${heading.text}" skips from H${previousLevel} to H${heading.level}.`)
      }
      previousLevel = heading.level
    }
  }

  const allowed = new Set(config.allowUnreferenced)
  for (const filePath of fileMap.keys()) {
    if (!configured.has(filePath) && !allowed.has(filePath)) {
      next.push(`Unreferenced documentation file docs/${filePath}.md.`)
    }
  }

  return next
}

const documentationProblems = collectProblems()

if (import.meta.env.DEV && documentationProblems.length > 0) {
  console.error(`LOAM documentation problems:\n${documentationProblems.map((problem) => `- ${problem}`).join('\n')}`)
}

export function getDocumentationProblems(): string[] {
  return documentationProblems
}

export function getDocument(path: string): LoadedDocument | undefined {
  const page = findPage(path)
  const parsed = readParsed(path)
  if (!page || !parsed) return undefined
  return {
    path: page.path,
    navTitle: page.title,
    sectionTitle: page.sectionTitle,
    title: parsed.title || page.title,
    description: parsed.description,
    body: parsed.body,
    headings: parsed.headings,
    plainText: toPlainText(parsed.body),
  }
}

export function getAllDocuments(): LoadedDocument[] {
  return getFlatPages()
    .map((page: FlatPage) => getDocument(page.path))
    .filter((document): document is LoadedDocument => document !== undefined)
}

export function getContentHeadings(document: LoadedDocument | undefined): Heading[] {
  if (!document) return []
  return document.headings.filter((heading) => heading.level === 2 || heading.level === 3)
}
