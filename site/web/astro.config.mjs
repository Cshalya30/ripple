import { defineConfig } from 'astro/config'
import react from '@astrojs/react'

/** Stops a production build that has the page-notes tool (Agentation) in it. */
const noDevTools = {
  name: 'no-dev-tools',
  apply: 'build',
  generateBundle(_, bundle) {
    for (const [file, part] of Object.entries(bundle)) {
      if (part.type === 'chunk' && (/agentation/i.test(part.code ?? '') || Object.keys(part.modules ?? {}).some((m) => m.includes('agentation')))) {
        throw new Error(`Agentation is in the production build (${file}). It is for development only.`)
      }
    }
  },
}

export default defineConfig({ integrations: [react()], build: { inlineStylesheets: 'always' }, devToolbar: { enabled: false }, vite: { plugins: [noDevTools] } })
