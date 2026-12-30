import { useEffect } from 'react'
import { Hero } from '../home/Hero'
import { Terminal } from '../home/Terminal'
import { FilesAndPrinciples, HomeFooter, TaskLoop, ThreeParts } from '../home/Sections'

export function HomePage() {
  useEffect(() => {
    document.title = 'LOAM'
  }, [])

  return (
    <div className="home-page">
      <div className="home-inner">
        <div className="hero-grid">
          <Hero />
          <Terminal />
        </div>
        <ThreeParts />
        <TaskLoop />
        <FilesAndPrinciples />
        <HomeFooter />
      </div>
    </div>
  )
}
