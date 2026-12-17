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
  return {
    plugins: [react()],
    define: { __BRAND__: JSON.stringify(brand) },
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
