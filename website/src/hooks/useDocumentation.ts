import { useMemo } from 'react'
import {
  getContentHeadings,
  getDocument,
  getDocumentationProblems,
  type LoadedDocument,
} from '../lib/documentation'
import type { Heading } from '../lib/markdown'
import { findPage, getFlatPages, getNavigation, type FlatPage } from '../lib/navigation'

export interface DocumentationView {
  title: string
  defaultPage: string
  page?: FlatPage
  document?: LoadedDocument
  headings: Heading[]
  previous?: FlatPage
  next?: FlatPage
  problems: string[]
}

export function useDocumentation(pagePath: string): DocumentationView {
  return useMemo(() => {
    const { config } = getNavigation()
    const pages = getFlatPages(config)
    const page = pagePath ? findPage(pagePath, config) : undefined
    const document = page ? getDocument(page.path) : undefined
    const index = page ? pages.findIndex((item) => item.path === page.path) : -1

    return {
      title: config.title,
      defaultPage: config.defaultPage,
      page,
      document,
      headings: getContentHeadings(document),
      previous: index > 0 ? pages[index - 1] : undefined,
      next: index >= 0 && index < pages.length - 1 ? pages[index + 1] : undefined,
      problems: getDocumentationProblems(),
    }
  }, [pagePath])
}
