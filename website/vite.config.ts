import path from 'node:path'
import { fileURLToPath } from 'node:url'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

const websiteRoot = path.dirname(fileURLToPath(import.meta.url))
const docsRoot = path.resolve(websiteRoot, '../docs')

export default defineConfig({
  plugins: [react()],
  server: {
    fs: {
      allow: [websiteRoot, docsRoot],
    },
  },
  preview: {
    fs: {
      allow: [websiteRoot, docsRoot],
    },
  },
})
