import { Search as SearchIcon } from 'lucide-react'
import { useEffect, useMemo, useRef, useState, type FocusEvent, type KeyboardEvent as ReactKeyboardEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { searchDocuments, type SearchHit } from '../../lib/search'

const SUGGESTIONS = ['verify', 'task', 'init', 'quick start']

function escapeRegExp(value: string): string {
  return value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
}

function HighlightedExcerpt({ text, terms }: { text: string; terms: string[] }) {
  if (terms.length === 0) return text
  const pattern = new RegExp(`(${terms.map(escapeRegExp).join('|')})`, 'ig')
  const exact = new RegExp(`^(?:${terms.map(escapeRegExp).join('|')})$`, 'i')
  return text.split(pattern).map((part, index) =>
    exact.test(part) ? <mark key={`${part}-${index}`}>{part}</mark> : <span key={`${part}-${index}`}>{part}</span>,
  )
}

/**
 * Search design: a real inline input in the header (not a modal).
 * Typing searches title + section + headings + body (including code-block
 * text), results appear in a dropdown under the input, and clicking or
 * pressing Enter opens that doc page. Ctrl/Cmd+K focuses the input.
 */
export function Search() {
  const navigate = useNavigate()
  const inputRef = useRef<HTMLInputElement>(null)
  const boxRef = useRef<HTMLDivElement>(null)
  const [query, setQuery] = useState('')
  const [open, setOpen] = useState(false)
  const [active, setActive] = useState(0)
  const results = useMemo(() => searchDocuments(query), [query])
  const showDropdown = open && (query.trim() !== '' || results.length > 0)

  useEffect(() => {
    function onKeyDown(event: KeyboardEvent) {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
        event.preventDefault()
        inputRef.current?.focus()
        inputRef.current?.select()
      }
    }
    window.addEventListener('keydown', onKeyDown)
    return () => window.removeEventListener('keydown', onKeyDown)
  }, [])

  useEffect(() => {
    setActive(0)
  }, [query])

  function openResult(result: SearchHit) {
    navigate(`/docs/${result.path}`)
    setOpen(false)
    setQuery('')
    inputRef.current?.blur()
  }

  function onKeyDown(event: ReactKeyboardEvent<HTMLInputElement>) {
    if (event.key === 'ArrowDown') {
      event.preventDefault()
      setOpen(true)
      setActive((current) => Math.min(current + 1, Math.max(results.length - 1, 0)))
    } else if (event.key === 'ArrowUp') {
      event.preventDefault()
      setActive((current) => Math.max(current - 1, 0))
    } else if (event.key === 'Enter' && results[active]) {
      event.preventDefault()
      openResult(results[active])
    } else if (event.key === 'Escape') {
      setQuery('')
      setOpen(false)
      inputRef.current?.blur()
    }
  }

  function onBlur(event: FocusEvent<HTMLDivElement>) {
    // Keep the dropdown open while focus stays inside the search box.
    if (!boxRef.current?.contains(event.relatedTarget as Node | null)) {
      setOpen(false)
    }
  }

  return (
    <div className="search-box" ref={boxRef} onBlur={onBlur}>
      <div className="search-input-wrap">
        <SearchIcon size={16} aria-hidden="true" />
        <input
          ref={inputRef}
          type="search"
          value={query}
          onChange={(event) => {
            setQuery(event.target.value)
            setOpen(true)
          }}
          onFocus={() => setOpen(true)}
          onKeyDown={onKeyDown}
          placeholder="Search docs…"
          aria-label="Search documentation"
          aria-expanded={showDropdown}
          aria-controls="search-results"
          aria-activedescendant={showDropdown && results[active] ? `search-result-${active}` : undefined}
          role="combobox"
          aria-autocomplete="list"
        />
        <kbd aria-hidden="true">Ctrl K</kbd>
      </div>
      {showDropdown ? (
        <div className="search-dropdown">
          {query.trim() === '' ? (
            <div className="search-suggestions">
              <span>Try:</span>
              {SUGGESTIONS.map((term) => (
                <button
                  key={term}
                  type="button"
                  className="search-suggestion"
                  onMouseDown={(event) => event.preventDefault()}
                  onClick={() => {
                    setQuery(term)
                    inputRef.current?.focus()
                  }}
                >
                  {term}
                </button>
              ))}
            </div>
          ) : results.length === 0 ? (
            <p className="search-empty">No pages match “{query.trim()}”. Try a command like “verify” or “init”.</p>
          ) : (
            <ul id="search-results" className="search-results" role="listbox" aria-label="Search results">
              {results.map((result, index) => (
                <li key={result.path}>
                  <button
                    id={`search-result-${index}`}
                    type="button"
                    role="option"
                    aria-selected={index === active}
                    className={index === active ? 'search-result active' : 'search-result'}
                    onMouseEnter={() => setActive(index)}
                    onMouseDown={(event) => event.preventDefault()}
                    onClick={() => openResult(result)}
                  >
                    <strong>{result.title}</strong>
                    <small>{result.sectionTitle}</small>
                    <p>
                      <HighlightedExcerpt text={result.excerpt} terms={result.terms} />
                    </p>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      ) : null}
    </div>
  )
}
