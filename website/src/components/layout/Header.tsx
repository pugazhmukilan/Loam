import { NavLink, useLocation } from 'react-router-dom'
import { PYPI_URL, REPO_URL } from '../../home/content'
import { Search } from '../common/Search'
import { ThemeToggle } from '../common/ThemeToggle'

const HOME_LINKS = [
  { href: '#workflow', label: 'Workflow' },
  { href: '#commands', label: 'Commands' },
  { href: '#files', label: 'Files' },
]

const SOURCE_LINKS = [
  { href: REPO_URL, label: 'GitHub' },
  { href: PYPI_URL, label: 'PyPI' },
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
        <nav className="header-nav" aria-label={isHome ? 'Home page sections' : 'Primary'}>
          {isHome ? (
            HOME_LINKS.map((link) => (
              <a
                key={link.href}
                href={link.href}
                className="header-nav-link header-nav-link-section"
              >
                {link.label}
              </a>
            ))
          ) : (
            <a href="/" className="header-nav-link header-nav-link-section">
              Home
            </a>
          )}
          {SOURCE_LINKS.map((link) => (
            <a
              key={link.label}
              href={link.href}
              className="header-nav-link header-nav-link-external"
              target="_blank"
              rel="noreferrer noopener"
            >
              {link.label} <span aria-hidden="true">↗</span>
            </a>
          ))}
        </nav>
        <div className="header-actions">
          <Search />
          <ThemeToggle />
        </div>
      </div>
    </header>
  )
}
