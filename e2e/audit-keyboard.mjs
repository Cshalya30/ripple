// Keyboard and reflow audit.
// Usage: RIPPLE_URL=http://localhost:8769 node audit-keyboard.mjs <outDir>
//  1. Tab through each route: every stop must be visible, have a name, and show a focus indicator
//  2. Reflow: no horizontal scroll at 320 px (WCAG 1.4.10) and at 720 x 450 (what 200% zoom leaves on a 1440 px screen)
import { launchBrowser, openSample, share } from './browser.mjs'
import fs from 'node:fs'

const BASE = process.env.RIPPLE_URL || 'http://localhost:8000'
const OUT = process.argv[2] || 'audit-out'
fs.mkdirSync(OUT, { recursive: true })
const browser = await launchBrowser()
const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } })
const pages = await Promise.all([1, 2, 3].map(() => ctx.newPage()))
const settle = async (page) => { await page.waitForLoadState('networkidle', { timeout: 3000 }).catch(() => {}); await page.waitForTimeout(500) }

const PUBLIC = ['/login', '/privacy', '/terms', '/no-such-page']
const APP = ['/app/today', '/app/engine', '/app/book', '/app/book?tab=ledger', '/app/khata', '/app/orders', '/app/orders?tab=purchase', '/app/orders?tab=new', '/app/inventory', '/app/bank', '/app/bank#ask', '/app/bank#statement', '/app/import', '/app/ask', '/app/everything', '/app/settings']
const out = { focus: [], reflow: [] }

async function tabThrough(page, path) {
  await page.setViewportSize({ width: 1440, height: 900 })
  await page.goto(`${BASE}${path}`); await settle(page)
  await page.evaluate(() => { document.activeElement?.blur?.(); window.scrollTo(0, 0) })
  const stops = []
  for (let i = 0; i < 45; i++) {
    await page.keyboard.press('Tab')
    const info = await page.evaluate(() => {
      const el = document.activeElement
      if (!el || el === document.body) return null
      const cs = getComputedStyle(el), r = el.getBoundingClientRect()
      const name = (el.getAttribute('aria-label') || el.labels?.[0]?.innerText || el.innerText || el.getAttribute('title') || el.getAttribute('placeholder') || el.getAttribute('name') || el.id || '').replace(/\s+/g, ' ').trim().slice(0, 40)
      const outline = [cs, getComputedStyle(el.parentElement)].some((c) => c.outlineStyle !== 'none' && parseFloat(c.outlineWidth) > 0) // a date box is focused part by part
      const shadow = cs.boxShadow && cs.boxShadow !== 'none'
      return { tag: el.tagName.toLowerCase(), name, visible: r.width > 0 && r.height > 0, indicator: outline || !!shadow, inDialog: !!el.closest('[role="dialog"]') }
    })
    if (!info) break
    stops.push(info)
  }
  const problems = stops.filter((s) => !s.visible || !s.name || !s.indicator)
  out.focus.push({ path, stops: stops.length, problems: problems.map((p) => `${p.tag}:"${p.name}" visible=${p.visible} indicator=${p.indicator}`) })
}

async function reflow(page, path, w, h) {
  await page.setViewportSize({ width: w, height: h })
  await page.goto(`${BASE}${path}`); await settle(page)
  const over = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)
  out.reflow.push({ path, width: w, overflow_px: over })
}

const job = (p) => async (page) => { await tabThrough(page, p); await reflow(page, p, 320, 640); await reflow(page, p, 720, 450) }
await share(PUBLIC.map(job), pages)
await openSample(ctx, BASE)
await share(APP.map(job), pages)

const summary = {
  routes_tabbed: out.focus.length,
  tab_stops: out.focus.reduce((n, f) => n + f.stops, 0),
  routes_with_focus_problems: out.focus.filter((f) => f.problems.length).map((f) => ({ path: f.path, problems: f.problems.slice(0, 6) })),
  reflow_overflows: out.reflow.filter((r) => r.overflow_px > 0),
}
fs.writeFileSync(`${OUT}/keyboard-reflow.json`, JSON.stringify({ summary, ...out }, null, 1))
console.log(JSON.stringify(summary, null, 1))
await browser.close()
