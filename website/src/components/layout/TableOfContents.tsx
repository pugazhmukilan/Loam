import { useEffect, useState } from 'react'
import type { Heading } from '../../lib/markdown'

export function TableOfContents({ headings, labelled = true }: { headings: Heading[]; labelled?: boolean }) {
  const [activeId, setActiveId] = useState(headings[0]?.id ?? '')

  useEffect(() => {
    setActiveId(headings[0]?.id ?? '')
    const elements = headings
      .map((heading) => document.getElementById(heading.id))
      .filter((element): element is HTMLElement => element !== null)
    if (elements.length === 0) return

    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries
          .filter((entry) => entry.isIntersecting)
          .sort((left, right) => left.boundingClientRect.top - right.boundingClientRect.top)
        if (visible[0]) setActiveId(visible[0].target.id)
      },
      { rootMargin: '-80px 0px -65% 0px', threshold: [0, 1] },
    )

    for (const element of elements) observer.observe(element)
    return () => observer.disconnect()
  }, [headings])

  if (headings.length === 0) return null

  return (
    <nav aria-label="On this page">
      {labelled ? <p className="toc-label">On this page</p> : null}
      <ul className="toc-list">
        {headings.map((heading) => (
          <li key={heading.id} className={heading.level === 3 ? 'depth-3' : 'depth-2'}>
            <a className={heading.id === activeId ? 'active' : undefined} href={`#${heading.id}`}>
              {heading.text}
            </a>
          </li>
        ))}
      </ul>
    </nav>
  )
}
