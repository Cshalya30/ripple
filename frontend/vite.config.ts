import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

/** Stops a production build that has the page-notes tool (Agentation) in it. */
const noDevTools = {
  name: 'no-dev-tools',
  apply: 'build' as const,
  generateBundle(_: unknown, bundle: Record<string, { type: string; code?: string; modules?: object }>) {
    for (const [file, part] of Object.entries(bundle)) {
      if (part.type === 'chunk' && (/agentation/i.test(part.code ?? '') || Object.keys(part.modules ?? {}).some((m) => m.includes('agentation')))) {
        throw new Error(`Agentation is in the production build (${file}). It is for development only.`)
      }
    }
  },
}

export default defineConfig(({ mode }) => ({
  plugins: [react(), noDevTools],
  server: {
    proxy: { '/api': { target: 'http://127.0.0.1:8000', changeOrigin: false } },
  },
  build: {
    chunkSizeWarningLimit: 900,
    rollupOptions: {
      output: {
        manualChunks: {
          react: ['react', 'react-dom', 'react-router-dom'],
          query: ['@tanstack/react-query', 'zustand', 'i18next', 'react-i18next'],
        },
      },
    },
  },
  // One test reads the website's sums. Without this it would need the website's packages installed, only for its tsconfig.
  ...(mode === 'test' ? { esbuild: { tsconfigRaw: '{"compilerOptions":{"target":"ES2022","useDefineForClassFields":true,"jsx":"react-jsx"}}' } } : {}),
  test: { environment: 'node' },
}) as never)
