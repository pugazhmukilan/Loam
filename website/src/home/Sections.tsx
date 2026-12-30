import { FILE_TREE, FOOTER_LINE, LICENSE, PRINCIPLES, REPO_URL, TASK_LOOP, THREE_PARTS, VERSION } from './content'

export function ThreeParts() {
  return (
    <section className="home-section" id="commands" aria-labelledby="three-parts-title">
      <h2 id="three-parts-title">Three parts, one foundation</h2>
      <div className="card-grid">
        {THREE_PARTS.map((part) => (
          <article className="home-card" key={part.title}>
            <h3>{part.title}</h3>
            <p>{part.text}</p>
          </article>
        ))}
      </div>
    </section>
  )
}

export function TaskLoop() {
  return (
    <section className="home-section" id="workflow" aria-labelledby="task-loop-title">
      <h2 id="task-loop-title">The task loop</h2>
      <p className="section-lede">
        Every agent follows the same loop, defined in <code>AGENTS.md</code> and the <code>.loam/workflows/</code>{' '}
        procedures it ships with.
      </p>
      <ol className="task-loop">
        {TASK_LOOP.map((step, index) => (
          <li key={step.stage}>
            <span className="task-loop-num" aria-hidden="true">
              {String(index + 1).padStart(2, '0')}
            </span>
            <div>
              <h3>{step.stage}</h3>
              <p>{step.detail}</p>
            </div>
          </li>
        ))}
      </ol>
    </section>
  )
}

export function FilesAndPrinciples() {
  return (
    <section className="home-section" id="files" aria-labelledby="files-title">
      <h2 id="files-title">Files, not hidden state</h2>
      <div className="files-grid">
        <div className="file-tree-wrap">
          <pre className="file-tree" aria-label="Files created by loam init">
            {FILE_TREE.map((entry) => (
              <span key={entry.path} className="tree-line">
                <span className="tree-path">{entry.path}</span>{' '}
                <span className="tree-comment"># {entry.comment}</span>
              </span>
            ))}
          </pre>
        </div>
        <ul className="principles">
          {PRINCIPLES.map((principle) => (
            <li key={principle.title}>
              <h3>{principle.title}</h3>
              <p>{principle.detail}</p>
            </li>
          ))}
        </ul>
      </div>
    </section>
  )
}

export function HomeFooter() {
  return (
    <footer className="home-footer">
      <p className="home-footer-line">{FOOTER_LINE}</p>
      <p className="home-footer-meta">
        <a href={REPO_URL} target="_blank" rel="noreferrer noopener">
          Source on GitHub ↗
        </a>{' '}
        · v{VERSION} · {LICENSE} license
      </p>
    </footer>
  )
}
