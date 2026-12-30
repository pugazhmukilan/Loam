import { useEffect, useState, type ReactNode } from 'react'
import type { Heading } from '../../lib/markdown'
import type { FlatPage } from '../../lib/navigation'
import { Breadcrumbs } from '../documentation/Breadcrumbs'
import { PageNavigation } from '../documentation/PageNavigation'
import { Sidebar } from './Sidebar'
import { TableOfContents } from './TableOfContents'

interface DocumentationLayoutProps {
  page: FlatPage
  headings: Heading[]
  problems: string[]
  previous?: FlatPage
  next?: FlatPage
  children: ReactNode
}

export function DocumentationLayout({
  page,
  headings,
  problems,
  previous,
  next,
  children,
}: DocumentationLayoutProps) {
  const [navOpen, setNavOpen] = useState(false)

  useEffect(() => {
    setNavOpen(false)
  }, [page.path])

  useEffect(() => {
    document.body.classList.toggle('scroll-lock', navOpen)
    return () => document.body.classList.remove('scroll-lock')
  }, [navOpen])

  return (
    <div className={navOpen ? 'docs-shell nav-open' : 'docs-shell'}>
      {problems.length > 0 ? (
        <div className="config-banner" role="alert">
          <strong>Documentation configuration has {problems.length} problem{problems.length === 1 ? '' : 's'}.</strong>
          <ul>
            {problems.slice(0, 8).map((problem) => (
              <li key={problem}>{problem}</li>
            ))}
          </ul>
        </div>
      ) : null}
      <div className="docs-toolbar">
        <button type="button" onClick={() => setNavOpen((open) => !open)} aria-expanded={navOpen}>
          {navOpen ? 'Close menu' : 'Menu'}
        </button>
      </div>
      {navOpen ? (
        <button type="button" className="sidebar-backdrop" aria-label="Close documentation menu" onClick={() => setNavOpen(false)} />
      ) : null}
      <div className={headings.length > 0 ? 'docs-grid' : 'docs-grid no-toc'}>
        <Sidebar currentPath={page.path} />
        <div className="doc-column">
          <article className="doc-article">
            <Breadcrumbs page={page} />
            {headings.length > 0 ? (
              <details className="toc-inline">
                <summary>On this page</summary>
                <TableOfContents headings={headings} labelled={false} />
              </details>
            ) : null}
            {children}
            <PageNavigation previous={previous} next={next} />
          </article>
        </div>
        {headings.length > 0 ? (
          <aside className="toc">
            <TableOfContents headings={headings} />
          </aside>
        ) : null}
      </div>
    </div>
  )
}
