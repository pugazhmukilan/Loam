import rawConfig from '../../../docs/docs.json'

export interface DocPage {
  title: string
  path: string
}

export interface DocSection {
  title: string
  pages: DocPage[]
}

export interface DocsConfig {
  title: string
  defaultPage: string
  sections: DocSection[]
  allowUnreferenced: string[]
}

export interface FlatPage extends DocPage {
  sectionTitle: string
}

export interface NavigationState {
  config: DocsConfig
  problems: string[]
}

const PAGE_PATH = /^[a-z0-9]+(?:-[a-z0-9]+)*(?:\/[a-z0-9]+(?:-[a-z0-9]+)*)+$/

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
}

function emptyConfig(): DocsConfig {
  return {
    title: 'LOAM Documentation',
    defaultPage: '',
    sections: [],
    allowUnreferenced: [],
  }
}

export function parseNavigation(input: unknown): NavigationState {
  const problems: string[] = []
  if (!isRecord(input)) {
    return { config: emptyConfig(), problems: ['docs.json must be a JSON object.'] }
  }

  const title = typeof input.title === 'string' ? input.title.trim() : ''
  if (!title) problems.push('docs.json needs a title.')

  const defaultPage = typeof input.defaultPage === 'string' ? input.defaultPage : ''
  if (!PAGE_PATH.test(defaultPage)) {
    problems.push('docs.json defaultPage must be a path such as "getting-started/introduction".')
  }

  const allowUnreferenced: string[] = []
  if (input.allowUnreferenced !== undefined) {
    if (!Array.isArray(input.allowUnreferenced)) {
      problems.push('docs.json allowUnreferenced must be an array of page paths.')
    } else {
      for (const entry of input.allowUnreferenced) {
        if (typeof entry !== 'string' || !PAGE_PATH.test(entry)) {
          problems.push(`allowUnreferenced entry "${String(entry)}" is not a valid page path.`)
        } else {
          allowUnreferenced.push(entry)
        }
      }
    }
  }

  const sections: DocSection[] = []
  const seenPaths = new Set<string>()
  const seenSections = new Set<string>()

  if (!Array.isArray(input.sections) || input.sections.length === 0) {
    problems.push('docs.json sections must be a non-empty array.')
  } else {
    input.sections.forEach((sectionValue, sectionIndex) => {
      if (!isRecord(sectionValue) || typeof sectionValue.title !== 'string' || !sectionValue.title.trim()) {
        problems.push(`Section ${sectionIndex + 1} needs a title.`)
        return
      }
      if (seenSections.has(sectionValue.title)) {
        problems.push(`Duplicate section title "${sectionValue.title}".`)
      }
      seenSections.add(sectionValue.title)

      const pages: DocPage[] = []
      if (!Array.isArray(sectionValue.pages) || sectionValue.pages.length === 0) {
        problems.push(`Section "${sectionValue.title}" needs at least one page.`)
      } else {
        sectionValue.pages.forEach((pageValue) => {
          if (!isRecord(pageValue)) {
            problems.push(`Section "${sectionValue.title}" contains a page that is not an object.`)
            return
          }
          const pageTitle = typeof pageValue.title === 'string' ? pageValue.title.trim() : ''
          const pagePath = typeof pageValue.path === 'string' ? pageValue.path : ''
          if (!pageTitle) problems.push(`Section "${sectionValue.title}" has a page without a title.`)
          if (!PAGE_PATH.test(pagePath)) {
            problems.push(
              `Page "${pageTitle || pagePath}" has an invalid path. Use a docs-relative path such as "cli/init".`,
            )
            return
          }
          if (seenPaths.has(pagePath)) problems.push(`Duplicate page path "${pagePath}".`)
          seenPaths.add(pagePath)
          pages.push({ title: pageTitle, path: pagePath })
        })
      }

      sections.push({ title: sectionValue.title, pages })
    })
  }

  if (defaultPage && !seenPaths.has(defaultPage)) {
    problems.push(`Default page "${defaultPage}" is not listed in sections.`)
  }

  return {
    config: {
      title: title || 'LOAM Documentation',
      defaultPage,
      sections,
      allowUnreferenced,
    },
    problems,
  }
}

const navigationState = parseNavigation(rawConfig)

export function getNavigation(): NavigationState {
  return navigationState
}

export function getFlatPages(config: DocsConfig = navigationState.config): FlatPage[] {
  return config.sections.flatMap((section) =>
    section.pages.map((page) => ({ ...page, sectionTitle: section.title })),
  )
}

export function findPage(path: string, config: DocsConfig = navigationState.config): FlatPage | undefined {
  return getFlatPages(config).find((page) => page.path === path)
}

export function isSafePagePath(path: string): boolean {
  return PAGE_PATH.test(path)
}
