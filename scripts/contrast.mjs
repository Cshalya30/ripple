#!/usr/bin/env node
// Contrast gate for the rebrand (PROMPT 01 §6). Reads the token files, computes WCAG 2.x contrast for every declared
// text/UI pair, and fails the build when a pair is below its minimum. It also fails any CSS rule that puts the brand
// SIGNATURE colour as text on a light ground: that pair fails AA in all three directions (rebrand-kit/DECISIONS.md #15).
//
// Usage: node scripts/contrast.mjs [css files...]
// Default files: frontend/src/brand/{tokens,brands,effects}.css when present, else rebrand-kit/brand/*.css,
// plus every .css under site/src (the marketing site) for the SIGNATURE-on-LIGHT lint.
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs'
import { dirname, join, relative, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const TEXT = 4.5, UI = 3.0

function luminance(hex) {
  const n = hex.replace('#', '')
  const full = n.length === 3 ? n.split('').map((c) => c + c).join('') : n
  const [r, g, b] = [0, 2, 4].map((i) => parseInt(full.slice(i, i + 2), 16) / 255)
    .map((c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4))
  return 0.2126 * r + 0.7152 * g + 0.0722 * b
}
export function ratio(fg, bg) {
  const [a, b] = [luminance(fg), luminance(bg)].sort((x, y) => y - x)
  return (a + 0.05) / (b + 0.05)
}

function stripComments(css) { return css.replace(/\/\*[\s\S]*?\*\//g, '') }

// Top-level and @media-nested rule blocks: [{ selector, body }]
function blocks(css) {
  const out = []
  const re = /([^{}]+)\{([^{}]*)\}/g
  let m
  while ((m = re.exec(stripComments(css)))) out.push({ selector: m[1].trim().replace(/^@media[^{]*$/, ''), body: m[2] })
  return out
}

function scopeVars(cssFiles) {
  const scopes = { ledger: {}, night: {}, A: {}, B: {}, C: {}, 'A-night': {}, 'B-night': {}, 'C-night': {} }
  for (const file of cssFiles) {
    for (const { selector, body } of blocks(readFileSync(file, 'utf8'))) {
      const targets = []
      // themes: the kit's data-theme, or the app's data-rb-theme (the app keeps data-theme for the legacy UI)
      if (/\[data-(rb-)?theme="ledger"\]|^:root\s*,|^:root$/m.test(selector) && !/theme="night"/.test(selector)) targets.push('ledger')
      if (/^\[data-(rb-)?theme="night"\]$/m.test(selector)) targets.push('night')
      for (const b of ['A', 'B', 'C']) {
        if (new RegExp(`\\[data-brand="${b}"\\]\\s*$`).test(selector)) targets.push(b)
        if (new RegExp(`\\[data-brand="${b}"\\]\\[data-rb-theme="night"\\]\\s*$`).test(selector)) targets.push(`${b}-night`)
      }
      if (!targets.length) continue
      for (const [, name, value] of body.matchAll(/(--[\w-]+)\s*:\s*([^;]+);/g)) for (const t of targets) scopes[t][name] = value.trim()
    }
  }
  // Composite scopes: a brand's accent is checked on the grounds it actually sits on (Ledger, and Night with that
  // brand's lifted night accent).
  for (const b of ['A', 'B', 'C']) {
    scopes[`${b}+ledger`] = { ...scopes.ledger, ...scopes[b] }
    scopes[`${b}+night`] = { ...scopes.night, ...scopes[b], ...scopes[`${b}-night`] }
  }
  return scopes
}

function resolveColor(scope, name, depth = 0) {
  const v = scope[name]
  if (!v || depth > 5) return undefined
  const ref = v.match(/^var\((--[\w-]+)\)$/)
  if (ref) return resolveColor(scope, ref[1], depth + 1)
  return /^#[0-9a-f]{3,6}$/i.test(v) ? v : undefined
}

// Pairs from rebrand-kit/reference/personas/run_C_design.md §B.3 (ledger, night) and 08 §6 (brands).
const LEDGER_GROUNDS = ['--bg-paper', '--bg-surface', '--bg-sunk']
const pairs = []
for (const fg of ['--ink-1', '--ink-2', '--ink-3', '--brand-blue', '--brand-kraft-ink', '--status-ok', '--status-watch', '--status-short'])
  for (const bg of LEDGER_GROUNDS) pairs.push(['ledger', fg, bg, TEXT])
for (const bg of LEDGER_GROUNDS) pairs.push(['ledger', '--rule-2', bg, UI])
for (const bg of ['--bg-paper', '--bg-surface']) pairs.push(['ledger', '--brand-blue-press', bg, TEXT], ['ledger', '--brand-kraft', bg, UI])
pairs.push(['ledger', '#FFFFFF', '--brand-blue', TEXT], ['ledger', '--brand-blue', '--brand-blue-tint', TEXT], ['ledger', '--ink-1', '--brand-blue-tint', TEXT])
for (const s of ['ok', 'watch', 'short']) pairs.push(['ledger', '#FFFFFF', `--status-${s}`, TEXT], ['ledger', `--status-${s}`, `--status-${s}-tint`, TEXT])

const NIGHT_GROUNDS = ['--bg-paper', '--bg-surface', '--bg-sunk']
for (const fg of ['--ink-1', '--ink-2', '--ink-3', '--brand-blue', '--brand-kraft', '--status-ok', '--status-watch', '--status-short'])
  for (const bg of NIGHT_GROUNDS) pairs.push(['night', fg, bg, TEXT])
for (const bg of NIGHT_GROUNDS) pairs.push(['night', '--rule-2', bg, UI])
pairs.push(['night', '--bg-paper', '--brand-blue', TEXT])
for (const s of ['ok', 'watch', 'short']) pairs.push(['night', `--status-${s}`, `--status-${s}-tint`, TEXT])

for (const b of ['A', 'B', 'C']) {
  pairs.push([b, '--brand-light', '--brand-dark', TEXT])          // hero text on the dark field
  pairs.push([b, '--brand-dark', '--brand-signature', TEXT])      // button: DARK text on SIGNATURE fill
  pairs.push([b, '--brand-signature', '--brand-dark', TEXT])      // SIGNATURE eyebrows/marks on the dark field
  pairs.push([b, '--brand-on-tint', '--brand-tint', TEXT])        // text on the tint, if ever
  pairs.push([b, '--brand-dark', '--brand-light', UI])            // focus ring / control borders on light use DARK
}

// Accent pairs (text-safe interactive colour per brand): links, focus, selection, chips, badges (bridge.css).
for (const b of ['A', 'B', 'C']) {
  for (const theme of ['ledger', 'night']) {
    const s = `${b}+${theme}`
    for (const bg of LEDGER_GROUNDS) pairs.push([s, '--accent', bg, TEXT])       // links and accent text
    pairs.push([s, '--bg-paper', '--accent', TEXT])                              // paper text on accent (badges, chips)
    pairs.push([s, '--accent', '--accent-tint', TEXT])                           // accent text on its own tint
    pairs.push([s, '--ink-1', '--accent-tint', TEXT])                            // body text on a selected/tinted row
  }
}

function defaultFiles() {
  const app = ['tokens', 'brands', 'effects', 'bridge', 'app'].map((n) => join(ROOT, 'frontend/src/brand', `${n}.css`))
  const kit = ['tokens', 'brands', 'effects'].map((n) => join(ROOT, 'rebrand-kit/brand', `${n}.css`))
  return app.every(existsSync) ? app : kit.filter(existsSync)
}
function walkCss(dir) {
  if (!existsSync(dir)) return []
  return readdirSync(dir).flatMap((n) => {
    const p = join(dir, n)
    if (n === 'node_modules' || n === 'dist') return []
    return statSync(p).isDirectory() ? walkCss(p) : /\.(css|astro)$/.test(n) ? [p] : []
  })
}

const files = process.argv.slice(2).length ? process.argv.slice(2).map((f) => resolve(f)) : defaultFiles()
const scopes = scopeVars(files)
let failures = 0
const rows = []
for (const [scope, fgName, bgName, min] of pairs) {
  const fg = fgName.startsWith('#') ? fgName : resolveColor(scopes[scope], fgName)
  const bg = bgName.startsWith('#') ? bgName : resolveColor(scopes[scope], bgName)
  if (!fg || !bg) { rows.push(`  ?    ${scope.padEnd(6)} ${fgName} on ${bgName}: not declared`); continue }
  const r = ratio(fg, bg)
  const ok = r >= min
  if (!ok) failures++
  rows.push(`  ${ok ? 'ok  ' : 'FAIL'} ${scope.padEnd(8)} ${r.toFixed(2).padStart(5)} (min ${min})  ${fgName} ${fg} on ${bgName} ${bg}`)
}

// Forbidden pair: SIGNATURE on LIGHT. It fails 4.5 (text) AND 3.0 (meaningful graphics, WCAG 1.4.11) in all three
// directions, so on light grounds SIGNATURE is decorative only (flute dividers, illustration), never text, a focus
// ring or a control boundary. Report it per brand, then lint every stylesheet for a rule that uses it as text.
for (const b of ['A', 'B', 'C']) {
  const s = resolveColor(scopes[b], '--brand-signature'), l = resolveColor(scopes[b], '--brand-light')
  if (s && l) rows.push(`  --   ${b.padEnd(6)} ${ratio(s, l).toFixed(2).padStart(5)} SIGNATURE on LIGHT: decorative only, never text or UI (lint below)`)
}
// Decorative SVG devices set `color` only so their strokes can use currentColor; they carry no text.
const DECORATIVE = /\.r-(ripple|flute|device|mark|rings)\b/
const lintFiles = [...new Set([...files, ...walkCss(join(ROOT, 'site/src')), ...walkCss(join(ROOT, 'frontend/src/brand'))])]
const lint = []
for (const file of lintFiles) {
  for (const { selector, body } of blocks(readFileSync(file, 'utf8'))) {
    if (!/(^|[;\s])color\s*:\s*var\(--brand-signature\)/.test(body) || DECORATIVE.test(selector)) continue
    const darkGround = /background(-color)?\s*:\s*var\(--brand-(dark|tint)\)/.test(body) || /\.r-(on-dark|grain)\b|\[data-ground="dark"\]/.test(selector)
    if (!darkGround) lint.push(`  FAIL ${relative(ROOT, file)}: "${selector.replace(/\s+/g, ' ')}" sets SIGNATURE text without a dark ground`)
  }
}
failures += lint.length

console.log(`Contrast check (WCAG 2.x) on ${files.map((f) => relative(ROOT, f)).join(', ')}`)
console.log(rows.join('\n'))
console.log(lint.length ? `SIGNATURE-on-LIGHT lint:\n${lint.join('\n')}` : 'SIGNATURE-on-LIGHT lint: no rule sets SIGNATURE text on a light ground')
if (failures) { console.error(`\n${failures} contrast failure(s).`); process.exit(1) }
console.log('\nAll declared pairs pass.')
