import { copyFileSync } from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const distDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../dist')
copyFileSync(path.join(distDir, 'index.html'), path.join(distDir, '404.html'))
