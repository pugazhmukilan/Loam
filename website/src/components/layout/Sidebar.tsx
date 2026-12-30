import { useEffect, useState } from 'react'
import { getNavigation } from '../../lib/navigation'
import { SidebarSection } from './SidebarSection'

export function Sidebar({ currentPath }: { currentPath?: string }) {
  const { config } = getNavigation()
  const currentSection = config.sections.find((section) =>
    section.pages.some((page) => page.path === currentPath),
  )?.title
  const [expanded, setExpanded] = useState<Record<string, boolean>>({})

  useEffect(() => {
    if (!currentSection) return
    setExpanded((current) => ({ ...current, [currentSection]: true }))
  }, [currentSection])

  return (
    <nav className="sidebar" aria-label="Documentation">
      {config.sections.map((section) => {
        const isExpanded = expanded[section.title] !== false
        return (
          <SidebarSection
            key={section.title}
            title={section.title}
            pages={section.pages}
            expanded={isExpanded}
            onToggle={() =>
              setExpanded((current) => ({
                ...current,
                [section.title]: current[section.title] === false,
              }))
            }
          />
        )
      })}
    </nav>
  )
}
