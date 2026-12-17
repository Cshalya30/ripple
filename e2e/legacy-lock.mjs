// Legacy lock: the rollback test from rebrand-kit/ROLLBACK.md.
// Proves that this branch, built with VITE_BRAND=legacy, still renders the pre-rebrand UI pixel for pixel.
//
// Instead of committed PNG baselines (which drift with fonts and anti-aliasing between Windows, macOS and the CI
// image), the reference is the frozen pre-rebrand build itself: both builds are served against ONE running backend,
// with one demo session and one frozen clock, and each screen is captured in both and compared on the same machine.
// The reference can't be "updated" by accident: it is whatever the `pre-rebrand` tag builds.
//
// Usage (backend running on --api, see .github/workflows/ci.yml job legacy-lock):
//   node legacy-lock.mjs --ref <pre-rebrand frontend/dist> --head <this branch frontend/dist> [--api URL] [--out DIR]
// Exit 1 if any screen differs; diff images go to --out (default visual-out/).
import { mkdirSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import pixelmatch from 'pixelmatch'
import { PNG } from 'pngjs'
import { launchBrowser } from './browser.mjs'
import { serveDist } from './serve-dist.mjs'

const args = Object.fromEntries(process.argv.slice(2).reduce((acc, a, i, all) => (a.startsWith('--') ? [...acc, [a.slice(2), all[i + 1]]] : acc), []))
if (!args.ref || !args.head) {
  console.error('usage: node legacy-lock.mjs --ref <dist> --head <dist> [--api http://127.0.0.1:8000] [--out visual-out]')
  process.exit(2)
}
const API = args.api ?? 'http://127.0.0.1:8000'
const OUT = args.out ?? 'visual-out'
const FROZEN = new Date('2026-10-14T09:00:00+05:30') // matches RIPPLE_TODAY=2026-10-14 used by the tests

// The screens named in PROMPT 01: Login, Today (1280 and 360 wide), Khata, Munim, Engine.
const SCREENS = [
  { name: 'login-1280', path: '/login', width: 1280, height: 800, signedIn: false },
  { name: 'today-1280', path: '/app/today', width: 1280, height: 800 },
  { name: 'today-360', path: '/app/today', width: 360, height: 800 },
  { name: 'khata-1280', path: '/app/khata', width: 1280, height: 800 },
  { name: 'munim-1280', path: '/app/today', width: 1280, height: 800, munim: true },
  { name: 'engine-1280', path: '/app/engine', width: 1280, height: 800 },
]

mkdirSync(OUT, { recursive: true })
const ref = await serveDist(args.ref, API)
const head = await serveDist(args.head, API)
const browser = await launchBrowser()

// One demo session for both builds: a private demo copy is created once, and its cookie (host 127.0.0.1, any port)
// is reused, so both builds show the same business and the same simulation results.
const boot = await browser.newContext()
const res = await boot.request.post(`${ref.url}/api/auth/demo`, { headers: { 'X-Ripple': '1' } })
if (!res.ok()) { console.error(`demo sign-in failed: ${res.status()} ${await res.text()}`); process.exit(1) }
const storageState = await boot.storageState()
await boot.close()

async function capture(base, screen) {
  const ctx = await browser.newContext({
    viewport: { width: screen.width, height: screen.height }, deviceScaleFactor: 1, reducedMotion: 'reduce',
    storageState: screen.signedIn === false ? undefined : storageState, locale: 'en-IN', timezoneId: 'Asia/Kolkata',
  })
  const page = await ctx.newPage()
  await page.clock.setFixedTime(FROZEN)
  await page.goto(base + screen.path, { waitUntil: 'networkidle' })
  if (screen.munim) {
    if (!(await page.getByRole('textbox', { name: 'Message to Munim' }).count())) await page.keyboard.press('m')
    await page.getByRole('textbox', { name: 'Message to Munim' }).waitFor({ timeout: 10000 })
  }
  await page.evaluate(() => document.fonts.ready)
  await page.waitForLoadState('networkidle')
  await page.waitForTimeout(700)
  const png = await page.screenshot({ fullPage: true, animations: 'disabled', caret: 'hide' })
  await ctx.close()
  return png
}

function compare(a, b) {
  if (a.equals(b)) return { pixels: 0 }
  const A = PNG.sync.read(a), B = PNG.sync.read(b)
  if (A.width !== B.width || A.height !== B.height) return { pixels: Infinity, size: `${A.width}x${A.height} vs ${B.width}x${B.height}` }
  const diff = new PNG({ width: A.width, height: A.height })
  const pixels = pixelmatch(A.data, B.data, diff.data, A.width, A.height, { threshold: 0 })
  return { pixels, diff: PNG.sync.write(diff) }
}

// Warm-up pass: lets the background risk job finish so both captures see the same settled numbers.
await new Promise((ok) => setTimeout(ok, 4000))
for (const s of SCREENS) await capture(ref.url, s).catch(() => {})

let failed = 0
for (const s of SCREENS) {
  let result
  for (let attempt = 1; attempt <= 2; attempt++) {
    const a = await capture(ref.url, s)
    const b = await capture(head.url, s)
    result = compare(a, b)
    if (result.pixels === 0) break
    if (attempt === 2) {
      writeFileSync(join(OUT, `${s.name}.ref.png`), a)
      writeFileSync(join(OUT, `${s.name}.head.png`), b)
      if (result.diff) writeFileSync(join(OUT, `${s.name}.diff.png`), result.diff)
    }
  }
  const ok = result.pixels === 0
  if (!ok) failed++
  console.log(`${ok ? 'same' : 'DIFF'}  ${s.name}${ok ? '' : `  (${result.size ?? `${result.pixels} px differ`}; see ${OUT}/)`}`)
}

await browser.close()
ref.server.close()
head.server.close()
if (failed) {
  console.error(`\nLegacy lock FAILED on ${failed} screen(s): VITE_BRAND=legacy no longer matches pre-rebrand. Stop and fix before the next prompt.`)
  process.exit(1)
}
console.log('\nLegacy lock passed: VITE_BRAND=legacy renders the pre-rebrand UI pixel for pixel.')
