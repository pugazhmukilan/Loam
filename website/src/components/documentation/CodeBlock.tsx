import { isValidElement, type ReactNode } from 'react'
import { CopyButton } from '../common/CopyButton'

function nodeText(node: ReactNode): string {
  if (typeof node === 'string' || typeof node === 'number') return String(node)
  if (Array.isArray(node)) return node.map(nodeText).join('')
  if (isValidElement<{ children?: ReactNode }>(node)) return nodeText(node.props.children)
  return ''
}

function languageOf(node: ReactNode): string | undefined {
  if (!isValidElement<{ className?: string }>(node)) return undefined
  const match = node.props.className?.match(/language-([\w-]+)/)
  return match?.[1]
}

export function CodeBlock({ children }: { children?: ReactNode }) {
  const codeChild = Array.isArray(children) ? children.find((child) => isValidElement(child)) : children
  const language = languageOf(codeChild)

  return (
    <div className="code-block">
      <div className="code-block-bar">
        <span>{language ?? 'text'}</span>
        <CopyButton text={nodeText(children).replace(/\n$/, '')} />
      </div>
      <pre>{children}</pre>
    </div>
  )
}
