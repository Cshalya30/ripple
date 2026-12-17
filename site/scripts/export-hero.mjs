// npm run export:hero — renders the hero of each direction from the same CSS as the site and writes:
//   exports/hero-{A,B,C}-1920x1080.jpg  (q85, ≤400 KB)  for the Canva deck cover/divider/closing and email
//   exports/hero-{A,B,C}.avif           (1200 wide, ≤40 KB) static fallback for WebViews and email
//   public/og-{A,B,C}.jpg               (1200×630) social preview, used by the site's og:image
// So the web and the deck share one grain. Needs Chrome/Chromium: BROWSER_PATH, or the default install path.
import { execFileSync } from 'node:child_process'
import { existsSync, mkdirSync, statSync } from 'node:fs'
import { createServer } from 'node:http'
import { readFile } from 'node:fs/promises'
import { extname, join } from 'node:path'
import { chromium } from 'playwright-core'
import sharp from 'sharp'

const root = new URL('..', import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1')
const outDir = join(root, 'dist-export')
// No shell: run Astro's CLI with node and an argument array.
execFileSync(process.execPath, [join(root, 'node_modules', 'astro', 'bin', 'astro.mjs'), 'build', '--outDir', outDir], { cwd: root, stdio: 'inherit', env: { ...process.env, PUBLIC_EXPORT: '1' } })

const TYPES = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.png': 'image/png', '.woff2': 'font/woff2', '.svg': 'image/svg+xml' }
const server = createServer(async (req, res) => {
  let p = join(outDir, decodeURIComponent(new URL(req.url, 'http://x').pathname))
  if (!extname(p)) p = join(p, 'index.html')
  try { res.writeHead(200, { 'content-type': TYPES[extname(p)] ?? 'application/octet-stream' }); res.end(await readFile(p)) }
  catch { res.writeHead(404); res.end() }
}).listen(0, '127.0.0.1')
await new Promise((r) => server.once('listening', r))
const base = `http://127.0.0.1:${server.address().port}`

const candidates = [process.env.BROWSER_PATH, 'C:/Program Files/Google/Chrome/Application/chrome.exe', '/usr/bin/google-chrome', '/usr/bin/chromium', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome']
const executablePath = candidates.find((p) => p && existsSync(p))
const browser = await chromium.launch({ executablePath })
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1, reducedMotion: 'reduce' })
mkdirSync(join(root, 'exports'), { recursive: true })

const kb = (f) => (statSync(f).size / 1024).toFixed(0)
for (const brand of ['A', 'B', 'C']) {
  await page.goto(`${base}/export-frames/${brand}/`, { waitUntil: 'networkidle' })
  await page.evaluate(() => document.fonts.ready)
  const png = await page.locator('[data-export]').screenshot({ type: 'png' })
  const jpg = join(root, 'exports', `hero-${brand}-1920x1080.jpg`)
  // q85 is the target; grain barely compresses, so step down only as far as the 400 KB cap needs (never below 72)
  let jq = 85
  for (; jq >= 72; jq -= 3) {
    await sharp(png).jpeg({ quality: jq, mozjpeg: true }).toFile(jpg)
    if (statSync(jpg).size <= 400 * 1024) break
  }
  // AVIF: step quality down until it fits 40 KB (grain is high-entropy, so this is the tight one)
  const avif = join(root, 'exports', `hero-${brand}.avif`)
  for (const q of [50, 44, 38, 32, 26, 20]) {
    await sharp(png).resize(1200).avif({ quality: q, effort: 6 }).toFile(avif)
    if (statSync(avif).size <= 40 * 1024) break
  }
  const og = join(root, 'public', `og-${brand}.jpg`)
  await sharp(png).resize(1200, 630, { fit: 'cover', position: 'left' }).jpeg({ quality: 80, mozjpeg: true }).toFile(og)
  const ok = statSync(jpg).size <= 400 * 1024 && statSync(avif).size <= 40 * 1024
  console.log(`${ok ? 'ok  ' : 'OVER'} ${brand}: jpg ${kb(jpg)} KB at q${jq} (≤400) · avif ${kb(avif)} KB (≤40) · og ${kb(og)} KB`)
  if (!ok) process.exitCode = 1
}
await browser.close()
server.close()
