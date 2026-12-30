import { Link } from 'react-router-dom'
import type { FlatPage } from '../../lib/navigation'

export function PageNavigation({ previous, next }: { previous?: FlatPage; next?: FlatPage }) {
  if (!previous && !next) return null

  return (
    <nav className="page-nav" aria-label="Pages">
      {previous ? (
        <Link to={`/docs/${previous.path}`}>
          <small>Previous</small>
          <strong>{previous.title}</strong>
        </Link>
      ) : (
        <span />
      )}
      {next ? (
        <Link className="next" to={`/docs/${next.path}`}>
          <small>Next</small>
          <strong>{next.title}</strong>
        </Link>
      ) : (
        <span />
      )}
    </nav>
  )
}
