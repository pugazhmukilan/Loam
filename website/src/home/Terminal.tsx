import { useRef, useState, type KeyboardEvent } from 'react'
import { COMMAND_DEMOS } from './content'

export function Terminal() {
  const [activeId, setActiveId] = useState(COMMAND_DEMOS[0].id)
  const tabRefs = useRef<Map<string, HTMLButtonElement>>(new Map())
  const active = COMMAND_DEMOS.find((demo) => demo.id === activeId) ?? COMMAND_DEMOS[0]

  function focusTab(index: number) {
    const demo = COMMAND_DEMOS[index]
    setActiveId(demo.id)
    tabRefs.current.get(demo.id)?.focus()
  }

  function onTabKeyDown(event: KeyboardEvent<HTMLButtonElement>) {
    const index = COMMAND_DEMOS.findIndex((demo) => demo.id === activeId)
    if (event.key === 'ArrowRight') {
      event.preventDefault()
      focusTab((index + 1) % COMMAND_DEMOS.length)
    } else if (event.key === 'ArrowLeft') {
      event.preventDefault()
      focusTab((index - 1 + COMMAND_DEMOS.length) % COMMAND_DEMOS.length)
    } else if (event.key === 'Home') {
      event.preventDefault()
      focusTab(0)
    } else if (event.key === 'End') {
      event.preventDefault()
      focusTab(COMMAND_DEMOS.length - 1)
    }
  }

  return (
    <div className="terminal">
      <div className="terminal-bar" role="tablist" aria-label="LOAM commands">
        {COMMAND_DEMOS.map((demo) => (
          <button
            key={demo.id}
            ref={(node) => {
              if (node) tabRefs.current.set(demo.id, node)
              else tabRefs.current.delete(demo.id)
            }}
            type="button"
            role="tab"
            id={`tab-${demo.id}`}
            aria-selected={demo.id === activeId}
            aria-controls={`panel-${demo.id}`}
            tabIndex={demo.id === activeId ? 0 : -1}
            className={demo.id === activeId ? 'terminal-tab active' : 'terminal-tab'}
            onClick={() => setActiveId(demo.id)}
            onKeyDown={onTabKeyDown}
          >
            {demo.id}
          </button>
        ))}
        <span className="terminal-dots" aria-hidden="true">
          <i /> <i /> <i />
        </span>
      </div>
      <div
        className="terminal-body"
        role="tabpanel"
        id={`panel-${active.id}`}
        aria-labelledby={`tab-${active.id}`}
      >
        <p className="terminal-command">
          <span aria-hidden="true">$ </span>
          {active.command}
          <span className="home-caret" aria-hidden="true">
            ▌
          </span>
        </p>
        <ol className="terminal-steps">
          {active.steps.map((step) => (
            <li key={step.title}>
              <strong>{step.title}</strong>
              <span>{step.detail}</span>
            </li>
          ))}
        </ol>
        <p className="terminal-result">
          <span aria-hidden="true">→ </span>
          {active.result}
        </p>
        {active.note ? <p className="terminal-note">{active.note}</p> : null}
      </div>
    </div>
  )
}
