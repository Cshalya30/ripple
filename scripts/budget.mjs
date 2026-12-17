#!/usr/bin/env node
// Bundle budget for the app (rebrand-kit/reference/personas/run_D_build.md §1.6): the JavaScript a phone must
// download before Today can render, gzipped. Today is imported statically by App.tsx, so it is the entry script plus
// every <link rel="modulepreload"> Vite writes into index.html. Lazy chunks (Engine, Orders, Settings...) don't count.
//
// Usage: node scripts/budget.mjs [frontend/dist] [--enforce]
//   Report-only by default (PROMPT 01). PROMPT 06 turns on --enforce in CI: Today ≤ 170 KB gz JS.
import { readFileSync, readdirSync, statSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { gzipSync } from 'node:zlib'

const args = process.argv.slice(2)
const enforce = args.includes('--enforce')
const dist = resolve(args.find((a) => !a.startsWith('--')) ?? 'frontend/dist')
const LIMIT_KB = 170

const html = readFileSync(join(dist, 'index.html'), 'utf8')
const scripts = [...html.matchAll(/<script[^>]+type="module"[^>]+src="([^"]+)"/g), ...html.matchAll(/<link[^>]+rel="modulepreload"[^>]+href="([^"]+)"/g)]
  .map((m) => m[1]).filter((v, i, a) => a.indexOf(v) === i)
const gz = (file) => gzipSync(readFileSync(join(dist, file.replace(/^\//, '')))).length

let total = 0
console.log(`Initial JS for Today (${dist}):`)
for (const s of scripts) { const n = gz(s); total += n; console.log(`  ${(n / 1024).toFixed(1).padStart(7)} KB  ${s}`) }
const css = readdirSync(join(dist, 'assets')).filter((f) => f.endsWith('.css'))
const cssGz = css.reduce((sum, f) => sum + gz(`assets/${f}`), 0)
const fonts = readdirSync(join(dist, 'assets')).filter((f) => f.endsWith('.woff2'))
const fontBytes = fonts.reduce((sum, f) => sum + statSync(join(dist, 'assets', f)).size, 0)
console.log(`  ${(total / 1024).toFixed(1).padStart(7)} KB  total gz JS (budget ${LIMIT_KB} KB${enforce ? ', enforced' : ', report only'})`)
console.log(`  ${(cssGz / 1024).toFixed(1).padStart(7)} KB  all CSS gz (${css.length} files)`)
console.log(`  ${(fontBytes / 1024).toFixed(1).padStart(7)} KB  all woff2 shipped (${fonts.length} files; the browser fetches only the subsets a page uses)`)
if (enforce && total / 1024 > LIMIT_KB) { console.error(`Over budget: ${(total / 1024).toFixed(1)} KB > ${LIMIT_KB} KB`); process.exit(1) }
