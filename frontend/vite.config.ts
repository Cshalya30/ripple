import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'

// VITE_BRAND = legacy (default) | A | B | C. Read once here and inlined as the literal __BRAND__, so a legacy build
// drops every rebrand branch at compile time (see src/brand/brand.ts and rebrand-kit/ROLLBACK.md).
function brandFrom(raw: string | undefined): 'legacy' | 'A' | 'B' | 'C' {
  const value = (raw ?? '').trim().toUpperCase()
  return value === 'A' || value === 'B' || value === 'C' ? value : 'legacy'
}

export default defineConfig(({ mode }) => {
  // VITE_BRAND comes from the environment, else frontend/.env*, else the repo-root .env (the file .env.example describes).
  const brand = brandFrom(loadEnv(mode, '.', 'VITE_').VITE_BRAND ?? loadEnv(mode, '..', 'VITE_').VITE_BRAND)
  // Rebrand builds swap main.tsx's legacy font imports without touching main.tsx: Anek Latin with the weight axis only
  // (45 KB instead of 104 KB with the width axis) and no IBM Plex Mono, since owner screens use Anek with tabular
  // figures (DECISIONS #18). A legacy build gets no aliases, so it stays byte-identical.
  const empty = '/src/brand/empty.css'   // root-relative: Vite resolves it against frontend/
  const alias = brand === 'legacy' ? [] : [
    { find: /^@fontsource-variable\/anek-latin\/standard\.css$/, replacement: '@fontsource-variable/anek-latin/wght.css' },
    { find: /^@fontsource\/ibm-plex-mono\/\d+\.css$/, replacement: empty },
  ]
  // Rebrand builds also patch index.html: preload the 45 KB weight-only Latin font instead of the 104 KB legacy one,
  // mark <html> with the brand before any script runs, and paint the Ledger paper from the first frame (the legacy
  // night ground would otherwise flash while rebrand.css loads). Inline <style> is allowed by the CSP; inline script
  // is not, so this stays static. A legacy build skips the plugin and its HTML is unchanged.
  const rebrandHtml = {
    name: 'ripple-rebrand-html',
    transformIndexHtml: {
      order: 'pre' as const,   // before Vite hashes the preload URL
      handler: (html: string) => html
        .replace('anek-latin-latin-standard-normal.woff2', 'anek-latin-latin-wght-normal.woff2')
        .replace('<html lang="en"', `<html lang="en" data-brand="${brand}"`)
        .replace('</title>', '</title>\n    <style>html[data-brand] body{background:var(--bg-paper,#FAF7F2);color:var(--ink-1,#1C1B19)}</style>'),
    },
  }
  return {
    plugins: brand === 'legacy' ? [react()] : [react(), rebrandHtml],
    define: { __BRAND__: JSON.stringify(brand) },
    resolve: { alias },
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
    test: { environment: 'node' },
  } as never
})
