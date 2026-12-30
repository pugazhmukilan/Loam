import { useEffect } from 'react'
import { Navigate, useParams } from 'react-router-dom'
import { MarkdownRenderer } from '../components/documentation/MarkdownRenderer'
import { DocumentationLayout } from '../components/layout/DocumentationLayout'
import { useDocumentation } from '../hooks/useDocumentation'
import { NotFoundPage } from './NotFoundPage'

export function DocsPage() {
  const params = useParams()
  const pagePath = (params['*'] ?? '').replace(/^\/+|\/+$/g, '')
  const view = useDocumentation(pagePath)

  useEffect(() => {
    if (view.page) document.title = `${view.page.title} · LOAM`
  }, [view.page])

  if (!pagePath) {
    if (!view.defaultPage) return <NotFoundPage />
    return <Navigate to={`/docs/${view.defaultPage}`} replace />
  }

  if (!view.page) return <NotFoundPage />

  return (
    <DocumentationLayout
      page={view.page}
      headings={view.headings}
      problems={view.problems}
      previous={view.previous}
      next={view.next}
    >
      {view.document ? (
        <MarkdownRenderer content={view.document.body} pagePath={view.document.path} />
      ) : (
        <div className="doc-error" role="alert">
          <h1>Missing documentation file</h1>
          <p>
            <code>docs/{view.page.path}.md</code> is listed in <code>docs.json</code>, but that file is not available
            to the site.
          </p>
        </div>
      )}
    </DocumentationLayout>
  )
}
