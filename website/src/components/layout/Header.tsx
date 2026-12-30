import { NavLink, useLocation } from 'react-router-dom'
import { Search } from '../common/Search'
import { ThemeToggle } from '../common/ThemeToggle'

const HOME_LINKS = [
  { href: '#workflow', label: 'Workflow' },
  { href: '#commands', label: 'Commands' },
  { href: '#files', label: 'Files' },
]

export function Header() {
  const { pathname } = useLocation()
  const isHome = pathname === '/'

  return (
    <header className="site-header">
      <div className="header-inner">
        <NavLink to="/" className="brand-logo" aria-label="LOAM home" end>
          <img src="/image-Photoroom.png" alt="LOAM" className="brand-logo-img" />
        </NavLink>
        {isHome ? (
          <nav className="header-nav" aria-label="Home page sections">
            {HOME_LINKS.map((link) => (
              <a key={link.href} href={link.href} className="header-nav-link">
                {link.label}
              </a>
            ))}
          </nav>
        ) : (
          <nav className="header-nav" aria-label="Primary">
            <NavLink to="/" end className="header-nav-link">
              Home
            </NavLink>
          </nav>
        )}
        <div className="header-actions">
          <Search />
          <ThemeToggle />
        </div>
      </div>
    </header>
  )
}
