import { type ReactNode } from 'react'
import ReactMarkdown, { type Components } from 'react-markdown'
import { Link } from 'react-router-dom'
import rehypeHighlight from 'rehype-highlight'
import rehypeSlug from 'rehype-slug'
import remarkGfm from 'remark-gfm'
import { isExternalHref, resolveDocumentationHref } from '../../lib/markdown'
import { Callout } from './Callout'
import { CodeBlock } from './CodeBlock'

function DocLink({ href, children, pagePath }: { href?: string; children?: ReactNode; pagePath: string }) {
  if (!href || /^\s*javascript:/i.test(href)) return <span>{children}</span>
  if (href.startsWith('#')) return <a href={href}>{children}</a>

  const route = resolveDocumentationHref(href, pagePath)
  if (route) return <Link to={route}>{children}</Link>
  if (isExternalHref(href)) {
    return (
      <a href={href} target="_blank" rel="noreferrer noopener">
        {children}
      </a>
    )
  }
  return <a href={href}>{children}</a>
}

function MarkdownImage({ src, alt }: { src?: string; alt?: string }) {
  if (!src) return null
  return <img className="doc-image" src={src} alt={alt ?? ''} />
}

export function MarkdownRenderer({ content, pagePath }: { content: string; pagePath: string }) {
  const components: Components = {
    a: ({ href, children }) => (
      <DocLink href={href} pagePath={pagePath}>
        {children}
      </DocLink>
    ),
    blockquote: ({ children }) => <Callout>{children}</Callout>,
    img: ({ src, alt }) => <MarkdownImage src={typeof src === 'string' ? src : undefined} alt={alt} />,
    pre: ({ children }) => <CodeBlock>{children}</CodeBlock>,
    table: ({ children }) => (
      <div className="table-scroll">
        <table>{children}</table>
      </div>
    ),
  }

  return (
    <div className="markdown">
      <ReactMarkdown remarkPlugins={[remarkGfm]} rehypePlugins={[rehypeSlug, rehypeHighlight]} components={components}>
        {content}
      </ReactMarkdown>
    </div>
  )
}
