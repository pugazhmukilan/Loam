import GithubSlugger from 'github-slugger'

export interface Heading {
  level: number
  text: string
  id: string
}

export interface ParsedMarkdown {
  title: string
  description: string
  body: string
  headings: Heading[]
  frontmatterError?: string
}

function unquote(value: string): string {
  if (
    (value.startsWith('"') && value.endsWith('"')) ||
    (value.startsWith("'") && value.endsWith("'"))
  ) {
    return value.slice(1, -1)
  }
  return value
}

function stripFencedCode(markdown: string): string {
  return markdown.replace(/```[\s\S]*?```/g, '')
}

export function extractHeadings(markdown: string): Heading[] {
  const slugger = new GithubSlugger()
  const headings: Heading[] = []
  const source = stripFencedCode(markdown)

  for (const match of source.matchAll(/^(#{1,6})[ \t]+(.+?)[ \t]*$/gm)) {
    const text = match[2]
      .replace(/\s+#+\s*$/, '')
      .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
      .replace(/[`*_]/g, '')
      .trim()
    headings.push({
      level: match[1].length,
      text,
      id: slugger.slug(text),
    })
  }

  return headings
}

export function parseMarkdown(raw: string): ParsedMarkdown {
  const match = raw.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?/)
  let title = ''
  let description = ''
  let body = raw
  let frontmatterError: string | undefined

  if (!match) {
    frontmatterError = 'Missing YAML frontmatter.'
  } else {
    body = raw.slice(match[0].length)
    for (const line of match[1].split(/\r?\n/)) {
      if (!line.trim()) continue
      const field = /^([A-Za-z0-9_-]+):\s*(.*)$/.exec(line)
      if (!field) {
        frontmatterError = `Invalid frontmatter line: ${line}`
        continue
      }
      const value = unquote(field[2].trim())
      if (field[1] === 'title') title = value
      if (field[1] === 'description') description = value
    }
  }

  return {
    title,
    description,
    body,
    headings: extractHeadings(body),
    frontmatterError,
  }
}

export function toPlainText(markdown: string): string {
  // Keep fenced-code content (without the ``` fences) so search can find
  // commands/terms that only appear in bash blocks, e.g. `loam verify`.
  const withCode = markdown.replace(/```[^\n]*\n([\s\S]*?)```/g, ' $1 ')
  return withCode
    .replace(/`([^`]+)`/g, '$1')
    .replace(/!\[[^\]]*]\([^)]*\)/g, ' ')
    .replace(/\[([^\]]+)]\([^)]*\)/g, '$1')
    .replace(/^#{1,6}[ \t]+/gm, '')
    .replace(/[*_>~|-]+/g, ' ')
    .replace(/\s+/g, ' ')
    .trim()
}

const PAGE_PATH = /^[a-z0-9]+(?:-[a-z0-9]+)*(?:\/[a-z0-9]+(?:-[a-z0-9]+)*)+$/

export function resolveDocumentationHref(href: string, currentPath: string): string | null {
  const trimmed = href.trim()
  if (
    trimmed === '' ||
    /^(?:javascript|data):/i.test(trimmed) ||
    trimmed.startsWith('#') ||
    trimmed.startsWith('mailto:') ||
    trimmed.startsWith('http://') ||
    trimmed.startsWith('https://') ||
    trimmed.startsWith('//')
  ) {
    return null
  }

  const hashIndex = trimmed.indexOf('#')
  const pathPart = (hashIndex === -1 ? trimmed : trimmed.slice(0, hashIndex)).trim()
  const hash = hashIndex === -1 ? '' : trimmed.slice(hashIndex)

  if (pathPart === '') return hash || null
  if (pathPart.startsWith('/') && !pathPart.startsWith('/docs/')) {
    return `${pathPart}${hash}`
  }

  let target = pathPart
  if (target.startsWith('/docs/')) {
    target = target.slice('/docs/'.length)
  } else {
    const stack = currentPath.split('/').slice(0, -1)
    for (const part of target.split('/')) {
      if (part === '' || part === '.') continue
      if (part === '..') stack.pop()
      else stack.push(part)
    }
    target = stack.join('/')
  }

  target = target.replace(/\.md$/i, '').replace(/\/$/, '')
  if (!PAGE_PATH.test(target)) return null
  return `/docs/${target}${hash}`
}

export function isExternalHref(href: string): boolean {
  return /^(?:https?:)?\/\//i.test(href) || href.startsWith('mailto:')
}
