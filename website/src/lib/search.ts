import { getAllDocuments, type LoadedDocument } from './documentation'

export interface SearchEntry {
  path: string
  title: string
  sectionTitle: string
  description: string
  headings: string
  text: string
}

export interface SearchHit extends SearchEntry {
  score: number
  excerpt: string
  terms: string[]
}

function buildIndex(): SearchEntry[] {
  return getAllDocuments().map((document: LoadedDocument) => ({
    path: document.path,
    title: document.navTitle,
    sectionTitle: document.sectionTitle,
    description: document.description,
    headings: document.headings.map((heading) => heading.text).join(' '),
    text: [document.navTitle, document.description, document.plainText].join(' '),
  }))
}

const searchIndex = buildIndex()

export function getSearchIndex(): SearchEntry[] {
  return searchIndex
}

function excerptAround(text: string, term: string): string {
  const at = text.toLowerCase().indexOf(term)
  if (at < 0) return text.slice(0, 160)
  const start = Math.max(0, at - 70)
  const end = Math.min(text.length, at + term.length + 110)
  const slice = text.slice(start, end).trim()
  return `${start > 0 ? '…' : ''}${slice}${end < text.length ? '…' : ''}`
}

export function searchDocuments(query: string, limit = 8): SearchHit[] {
  const terms = query.toLowerCase().trim().split(/\s+/).filter(Boolean)
  if (terms.length === 0) return []

  const hits: SearchHit[] = []
  for (const entry of searchIndex) {
    const title = entry.title.toLowerCase()
    const description = entry.description.toLowerCase()
    const headings = entry.headings.toLowerCase()
    const body = entry.text.toLowerCase()
    const matchesAll = terms.every(
      (term) => title.includes(term) || description.includes(term) || headings.includes(term) || body.includes(term),
    )
    if (!matchesAll) continue

    let score = 0
    for (const term of terms) {
      if (title.includes(term)) score += 12
      if (description.includes(term)) score += 6
      if (headings.includes(term)) score += 5
      if (body.includes(term)) score += 2
    }
    if (title.includes(terms.join(' '))) score += 8

    hits.push({
      ...entry,
      score,
      excerpt: excerptAround(entry.text, terms[0]),
      terms,
    })
  }

  hits.sort((left, right) => right.score - left.score || left.title.localeCompare(right.title))
  return hits.slice(0, limit)
}
