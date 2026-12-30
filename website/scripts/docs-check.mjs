import { existsSync, readdirSync, readFileSync } from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const docsDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../docs')
const pagePathPattern = /^[a-z0-9]+(?:-[a-z0-9]+)*(?:\/[a-z0-9]+(?:-[a-z0-9]+)*)+$/
const errors = []

function fail(message) {
  errors.push(message)
}

function isObject(value) {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
}

function unquote(value) {
  if (
    (value.startsWith('"') && value.endsWith('"')) ||
    (value.startsWith("'") && value.endsWith("'"))
  ) {
    return value.slice(1, -1)
  }
  return value
}

function parseFrontmatter(raw) {
  const match = raw.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?/)
  if (!match) {
    return { error: 'missing YAML frontmatter', title: '', description: '', body: raw }
  }

  let title = ''
  let description = ''
  for (const line of match[1].split(/\r?\n/)) {
    if (!line.trim()) continue
    const field = /^([A-Za-z0-9_-]+):\s*(.*)$/.exec(line)
    if (!field) {
      return {
        error: `invalid frontmatter line "${line}"`,
        title,
        description,
        body: raw.slice(match[0].length),
      }
    }
    const value = unquote(field[2].trim())
    if (field[1] === 'title') title = value
    if (field[1] === 'description') description = value
  }

  return { title, description, body: raw.slice(match[0].length) }
}

function stripCode(markdown) {
  return markdown.replace(/```[\s\S]*?```/g, '').replace(/`[^`\n]*`/g, '')
}

function extractHeadings(body) {
  const headings = []
  const source = stripCode(body)
  for (const match of source.matchAll(/^(#{1,6})[ \t]+(.+?)[ \t]*$/gm)) {
    headings.push({
      level: match[1].length,
      text: match[2].replace(/\s+#+\s*$/, '').trim(),
    })
  }
  return headings
}

function resolvePage(currentPath, href) {
  const trimmed = href.trim()
  if (
    trimmed === '' ||
    trimmed.startsWith('#') ||
    trimmed.startsWith('mailto:') ||
    trimmed.startsWith('http://') ||
    trimmed.startsWith('https://') ||
    trimmed.startsWith('//')
  ) {
    return { kind: 'skip' }
  }

  const hashIndex = trimmed.indexOf('#')
  const pathPart = (hashIndex === -1 ? trimmed : trimmed.slice(0, hashIndex)).trim()
  if (pathPart === '') return { kind: 'skip' }
  if (/\s/.test(pathPart)) return { kind: 'invalid', href: trimmed }

  let target = pathPart
  if (target.startsWith('/docs/')) {
    target = target.slice('/docs/'.length)
  } else if (target.startsWith('/')) {
    return { kind: 'skip' }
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
  if (!pagePathPattern.test(target)) return { kind: 'invalid', href: trimmed }
  return { kind: 'page', path: target }
}

function walkMarkdown(directory, prefix = '') {
  const found = []
  for (const entry of readdirSync(directory, { withFileTypes: true })) {
    const relative = prefix ? `${prefix}/${entry.name}` : entry.name
    const fullPath = path.join(directory, entry.name)
    if (entry.isDirectory()) {
      found.push(...walkMarkdown(fullPath, relative))
    } else if (entry.isFile() && entry.name.endsWith('.md')) {
      found.push(relative.replace(/\\/g, '/').replace(/\.md$/, ''))
    }
  }
  return found
}

let config
try {
  config = JSON.parse(readFileSync(path.join(docsDir, 'docs.json'), 'utf8'))
} catch (error) {
  const message = error instanceof Error ? error.message : String(error)
  console.error(`docs/docs.json is not valid JSON.\n${message}`)
  process.exit(1)
}

if (!isObject(config)) fail('docs.json must be an object.')
if (typeof config.title !== 'string' || config.title.trim() === '') {
  fail('docs.json title must be a non-empty string.')
}
if (typeof config.defaultPage !== 'string' || !pagePathPattern.test(config.defaultPage)) {
  fail('docs.json defaultPage must be a documentation path such as "getting-started/introduction".')
}
if (!Array.isArray(config.sections) || config.sections.length === 0) {
  fail('docs.json sections must be a non-empty array.')
}

const allowUnreferenced = new Set()
if (config.allowUnreferenced !== undefined) {
  if (!Array.isArray(config.allowUnreferenced)) {
    fail('docs.json allowUnreferenced must be an array of page paths.')
  } else {
    for (const entry of config.allowUnreferenced) {
      if (typeof entry !== 'string' || !pagePathPattern.test(entry)) {
        fail(`allowUnreferenced entry "${String(entry)}" is not a valid page path.`)
      } else {
        allowUnreferenced.add(entry)
      }
    }
  }
}

const pages = []
const seenPaths = new Set()
const seenSections = new Set()

if (Array.isArray(config.sections)) {
  config.sections.forEach((section, sectionIndex) => {
    if (!isObject(section) || typeof section.title !== 'string' || section.title.trim() === '') {
      fail(`Section ${sectionIndex + 1} needs a title.`)
      return
    }
    if (seenSections.has(section.title)) fail(`Duplicate section title "${section.title}".`)
    seenSections.add(section.title)
    if (!Array.isArray(section.pages) || section.pages.length === 0) {
      fail(`Section "${section.title}" needs at least one page.`)
      return
    }

    section.pages.forEach((page, pageIndex) => {
      if (!isObject(page)) {
        fail(`Section "${section.title}" page ${pageIndex + 1} must be an object.`)
        return
      }
      if (typeof page.title !== 'string' || page.title.trim() === '') {
        fail(`Section "${section.title}" has a page without a title.`)
      }
      if (typeof page.path !== 'string' || !pagePathPattern.test(page.path)) {
        fail(
          `Page "${String(page.title)}" has invalid path "${String(page.path)}". Paths stay inside docs/ and look like "cli/init".`,
        )
        return
      }
      if (seenPaths.has(page.path)) fail(`Duplicate page path "${page.path}".`)
      seenPaths.add(page.path)
      pages.push({ title: page.title, path: page.path })
    })
  })
}

if (typeof config.defaultPage === 'string' && !seenPaths.has(config.defaultPage)) {
  fail(`Default page "${config.defaultPage}" is not listed in sections.`)
}

const configured = new Set(pages.map((page) => page.path))

for (const page of pages) {
  const filePath = path.resolve(docsDir, `${page.path}.md`)
  const relativeFile = path.relative(docsDir, filePath)
  if (relativeFile.startsWith('..') || path.isAbsolute(relativeFile)) {
    fail(`Page "${page.path}" points outside the docs directory.`)
    continue
  }
  if (!existsSync(filePath)) {
    fail(`Missing Markdown file docs/${page.path}.md.`)
    continue
  }

  const parsed = parseFrontmatter(readFileSync(filePath, 'utf8'))
  if (parsed.error) fail(`${page.path}: ${parsed.error}.`)
  if (!parsed.title) fail(`${page.path}: frontmatter title is required.`)
  else if (parsed.title !== page.title) {
    fail(
      `${page.path}: frontmatter title "${parsed.title}" does not match navigation title "${page.title}".`,
    )
  }
  if (!parsed.description) fail(`${page.path}: frontmatter description is required.`)

  const prose = stripCode(parsed.body)
  if (/<\/?[a-z][\s\S]*?>/i.test(prose)) {
    fail(`${page.path}: raw HTML is not allowed in documentation Markdown.`)
  }

  const headings = extractHeadings(parsed.body)
  const h1Count = headings.filter((heading) => heading.level === 1).length
  if (h1Count !== 1) fail(`${page.path}: expected exactly one H1, found ${h1Count}.`)
  let previousLevel = 0
  for (const heading of headings) {
    if (previousLevel > 0 && heading.level > previousLevel + 1) {
      fail(`${page.path}: heading "${heading.text}" skips from H${previousLevel} to H${heading.level}.`)
    }
    previousLevel = heading.level
  }

  const linkSource = parsed.body.replace(/```[\s\S]*?```/g, '')
  for (const match of linkSource.matchAll(/\[(?:\\.|[^\]])*]\(([^)]+)\)/g)) {
    const resolved = resolvePage(page.path, match[1])
    if (resolved.kind === 'invalid') {
      fail(`${page.path}: cannot resolve link "${match[1]}".`)
    } else if (resolved.kind === 'page' && !configured.has(resolved.path)) {
      fail(`${page.path}: link "${match[1]}" points to missing page "${resolved.path}".`)
    }
  }
}

for (const filePath of walkMarkdown(docsDir)) {
  if (!configured.has(filePath) && !allowUnreferenced.has(filePath)) {
    fail(`Unreferenced documentation file docs/${filePath}.md. Add it to docs.json or allowUnreferenced.`)
  }
}

if (errors.length > 0) {
  console.error(`Documentation check failed (${errors.length})`)
  for (const error of errors) console.error(`- ${error}`)
  process.exit(1)
}

console.log(`Documentation check passed (${pages.length} pages).`)
