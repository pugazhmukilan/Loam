import { Link } from 'react-router-dom'
import type { FlatPage } from '../../lib/navigation'

export function Breadcrumbs({ page }: { page: FlatPage }) {
  return (
    <nav className="breadcrumbs" aria-label="Breadcrumb">
      <Link to="/docs">Docs</Link>
      <span aria-hidden="true">/</span>
      <span>{page.sectionTitle}</span>
      <span aria-hidden="true">/</span>
      <span aria-current="page">{page.title}</span>
    </nav>
  )
}
