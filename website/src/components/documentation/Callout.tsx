import { isValidElement, type ReactNode } from 'react'

function nodeText(node: ReactNode): string {
  if (typeof node === 'string' || typeof node === 'number') return String(node)
  if (Array.isArray(node)) return node.map(nodeText).join('')
  if (isValidElement<{ children?: ReactNode }>(node)) return nodeText(node.props.children)
  return ''
}

export function Callout({ children }: { children?: ReactNode }) {
  const text = nodeText(children).trim().toLowerCase()
  const tone = text.startsWith('warning') || text.startsWith('caution') ? 'warning' : text.startsWith('tip') ? 'tip' : 'note'
  return <blockquote className={`callout callout-${tone}`}>{children}</blockquote>
}
