import { useEffect } from 'react'
import { Link } from 'react-router-dom'

export function NotFoundPage() {
  useEffect(() => {
    document.title = 'Page not found · LOAM'
  }, [])

  return (
    <div className="narrow-page">
      <p className="eyebrow">404</p>
      <h1>Page not found</h1>
      <p className="lede">That address is not a LOAM page. The documentation routes come from docs.json.</p>
      <div className="actions">
        <Link className="button primary" to="/">
          Home
        </Link>
        <Link className="button" to="/docs">
          Documentation
        </Link>
      </div>
    </div>
  )
}
