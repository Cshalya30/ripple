// Brand smoke + accessibility (PROMPT 01 §3-4): serves one frontend build against a running backend, checks that the
// build carries the brand it was built for, that pages render without console errors, and runs axe-core.
// axe findings are a warning on legacy routes and a failure (serious/critical) on rebrand routes.
//
// Usage: node brand-smoke.mjs --dist ../frontend/dist --brand A [--api http://127.0.0.1:8000] [--out brand-out]
import fs from 'node:fs'
import { createRequire } from 'node:module'
import { launchBrowser } from './browser.mjs'
import { serveDist } from './serve-dist.mjs'

const args = Object.fromEntries(process.argv.slice(2).reduce((acc, a, i, all) => (a.startsWith('--') ? [...acc, [a.slice(2), all[i + 1]]] : acc), []))
const API = args.api ?? 'http://127.0.0.1:8000'
const BRAND = args.brand ?? 'legacy'
const OUT = args.out ?? 'brand-out'
fs.mkdirSync(OUT, { recursive: true })
const axeSource = fs.readFileSync(createRequire(import.meta.url).resolve('axe-core/axe.min.js'), 'utf8')

// Routes the rebrand owns are held to "no serious or critical axe violations". The rest are the legacy screens,
// reported only until PROMPT 06 restyles them. Rebrand builds also fail on any "k" amount on an owner screen
// (PROMPT 02 §6): money is ₹50,000 or ₹1.39 lakh, never ₹50k.
const REBRAND = BRAND !== 'legacy'
const K_AMOUNT = /\d(\.\d)?k\b/gi
const ROUTES = [
  { path: '/login', signedIn: false, rebrandOwned: REBRAND },
  { path: '/app/today', rebrandOwned: false },
  ...(REBRAND ? ['/app/khata', '/app/book', '/app/orders', '/app/inventory'].map((path) => ({ path, rebrandOwned: false })) : []),
  ...(REBRAND ? [{ path: '/_brand', signedIn: false, rebrandOwned: true }] : []),
]

const site = await serveDist(args.dist, API)
const browser = await launchBrowser()
const boot = await browser.newContext()
const demo = await boot.request.post(`${site.url}/api/auth/demo`, { headers: { 'X-Ripple': '1' } })
const storageState = demo.ok() ? await boot.storageState() : undefined
await boot.close()

let failures = 0
const report = []
for (const r of ROUTES) {
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 }, bypassCSP: true, storageState: r.signedIn === false ? undefined : storageState })
  const page = await ctx.newPage()
  const errors = []
  page.on('pageerror', (e) => errors.push(String(e)))
  page.on('console', (m) => { if (m.type() === 'error' && !/favicon|Failed to load resource/.test(m.text())) errors.push(m.text()) })
  const res = await page.goto(site.url + r.path, { waitUntil: 'networkidle' })
  await page.waitForTimeout(500)
  const brand = await page.evaluate(() => document.documentElement.dataset.brand)
  if (r.optional && (await page.title()).startsWith('Page not found')) { await ctx.close(); continue }
  await page.addScriptTag({ content: axeSource })
  const axe = await page.evaluate(async () => (await window.axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21aa'] })).violations
    .map((v) => ({ id: v.id, impact: v.impact, nodes: v.nodes.length, help: v.help })))
  const serious = axe.filter((v) => v.impact === 'serious' || v.impact === 'critical')
  const brandOk = brand === BRAND
  const kAmounts = REBRAND ? ((await page.evaluate(() => document.body.innerText)).match(K_AMOUNT) ?? []) : []
  const fail = !brandOk || errors.length > 0 || kAmounts.length > 0 || (r.rebrandOwned && serious.length > 0)
  if (fail) failures++
  await page.screenshot({ path: `${OUT}/${BRAND}${r.path.replace(/\//g, '_')}.png`, fullPage: true })
  report.push({ path: r.path, status: res?.status(), brand, errors, kAmounts, axe })
  console.log(`${fail ? 'FAIL' : 'ok  '} ${r.path}  brand=${brand}${brandOk ? '' : ` (expected ${BRAND})`}  console-errors=${errors.length}  axe=${axe.length} (${serious.length} serious/critical${r.rebrandOwned ? ', gated' : ', report only'})`)
  for (const v of axe) console.log(`       ${v.impact.padEnd(8)} ${v.id} ×${v.nodes}: ${v.help}`)
  for (const e of errors) console.log(`       console: ${e.slice(0, 200)}`)
  if (kAmounts.length) console.log(`       "k" amounts on screen: ${kAmounts.join(', ')}`)
  await ctx.close()
}
fs.writeFileSync(`${OUT}/report-${BRAND}.json`, JSON.stringify(report, null, 2))
await browser.close()
site.server.close()
process.exit(failures ? 1 : 0)
