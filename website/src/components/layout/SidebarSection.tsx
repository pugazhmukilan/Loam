import { ChevronRight } from 'lucide-react'
import { useId } from 'react'
import { NavLink } from 'react-router-dom'
import type { DocPage } from '../../lib/navigation'

interface SidebarSectionProps {
  title: string
  pages: DocPage[]
  expanded: boolean
  onToggle: () => void
}

export function SidebarSection({ title, pages, expanded, onToggle }: SidebarSectionProps) {
  const panelId = useId()

  return (
    <div className="sidebar-section">
      <button
        type="button"
        className="sidebar-section-toggle"
        aria-expanded={expanded}
        aria-controls={panelId}
        onClick={onToggle}
      >
        <ChevronRight className={expanded ? 'chevron open' : 'chevron'} size={15} aria-hidden="true" />
        <span>{title}</span>
      </button>
      {expanded ? (
        <ul id={panelId} className="sidebar-pages">
          {pages.map((page) => (
            <li key={page.path}>
              <NavLink
                to={`/docs/${page.path}`}
                className={({ isActive }) => (isActive ? 'sidebar-link active' : 'sidebar-link')}
              >
                {page.title}
              </NavLink>
            </li>
          ))}
        </ul>
      ) : null}
    </div>
  )
}
