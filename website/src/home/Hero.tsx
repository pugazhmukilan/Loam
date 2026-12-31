import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { Copy, Check } from 'lucide-react'
import { FIRST_COMMAND, INSTALL_HINT, PYPI_URL, TAGLINE } from './content'

function Banner() {
  return <img className="home-banner" src="/image-Photoroom.png" alt="LOAM" />
}

function CopyButton({ command }: { command: string }) {
  const [copied, setCopied] = useState(false)
  const timer = useRef<number | undefined>(undefined)

  useEffect(() => () => window.clearTimeout(timer.current), [])

  async function copy() {
    let ok = false
    try {
      await navigator.clipboard.writeText(command)
      ok = true
    } catch {
      const area = document.createElement('textarea')
      area.value = command
      area.setAttribute('readonly', '')
      area.style.position = 'absolute'
      area.style.left = '-9999px'
      document.body.appendChild(area)
      area.select()
      try {
        ok = document.execCommand('copy')
      } catch {
        ok = false
      }
      document.body.removeChild(area)
    }
    if (ok) {
      setCopied(true)
      window.clearTimeout(timer.current)
      timer.current = window.setTimeout(() => setCopied(false), 2000)
    }
  }

  return (
    <button type="button" className="copy-command-btn" onClick={copy} aria-live="polite">
      {copied ? <Check size={14} aria-hidden="true" /> : <Copy size={14} aria-hidden="true" />}
      {copied ? 'Copied' : 'Copy'}
    </button>
  )
}

export function Hero() {
  return (
    <div className="hero-copy">
      <p className="hero-label">Harness engineering framework + CLI</p>
      <h1 className="hero-title">
        <Banner />
      </h1>
      <p className="hero-tagline">{TAGLINE}</p>
      <p className="hero-support">
        Your coding agent wakes up with total amnesia. LOAM gives it instructions, context, tasks and verification,
        as plain files inside your existing project.
      </p>
      <div className="hero-install">
        <div className="hero-install-head">
          <span className="hero-install-label">Install from PyPI</span>
          <a className="hero-install-link" href={PYPI_URL} target="_blank" rel="noreferrer noopener">
            pypi.org/project/loam-foundation <span aria-hidden="true">↗</span>
          </a>
        </div>
        <div className="hero-install-command">
          <code>{INSTALL_HINT}</code>
          <CopyButton command={INSTALL_HINT} />
        </div>
      </div>
      <div className="hero-actions">
        <Link className="button hero-docs-btn" to="/docs">
          Enter the docs <span aria-hidden="true">→</span>
        </Link>
      </div>
      <div className="copy-command">
        <code>
          <span aria-hidden="true">$ </span>
          {FIRST_COMMAND}
        </code>
        <CopyButton command={FIRST_COMMAND} />
      </div>
    </div>
  )
}
