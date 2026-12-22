// Ripple marketing site (rebrand-kit PROMPT 03). Static output; the brand CSS, grain tiles and device geometry come
// from the app's single source of truth in ../frontend/src/brand, so the site, app and deck exports share one look.
import { defineConfig } from 'astro/config'

export default defineConfig({
  site: process.env.PUBLIC_SITE_URL || 'https://ripple.pages.dev',
  output: 'static',
  trailingSlash: 'ignore',
  build: { inlineStylesheets: 'always', format: 'directory' },
  compressHTML: true,
  vite: {
    server: { fs: { allow: ['..'] } },
    // Small images and fonts inline; scripts never do, because the CSP is script-src 'self' (no inline script).
    build: { assetsInlineLimit: (file, content) => (/\.(m?js|ts)$/.test(file) ? false : content.length < 6144) },
  },
})
