// npm run audit [-- --dist dist] — budget and contrast gate for the built site (rebrand-kit PROMPT 03 exit criteria):
//   · client JS ≤30 KB gzip, effect assets ≤30 KB, no third-party requests
//   · hero/band/closing text contrast ≥4.5:1 against the LIGHTEST background pixel under each text box
//     (text hidden, grain and gradient included), on desktop and phone.
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs'
import { createServer } from 'node:http'
import { extname, join } from 'node:path'
import { gzipSync } from 'node:zlib'
import { chromium } from 'playwright-core'
import sharp from 'sharp'

const root = new URL('..', import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1')
const dist = join(root, process.argv.includes('--dist') ? process.argv[process.argv.indexOf('--dist') + 1] : 'dist')
const walk = (d) => readdirSync(d).flatMap((n) => (statSync(join(d, n)).isDirectory() ? walk(join(d, n)) : [join(d, n)]))
const files = walk(dist)
let failures = 0
const check = (ok, line) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${line}`); if (!ok) failures++ }

// 1. Bytes. Inline <script type="module"> in the HTML counts as JS too.
const js = files.filter((f) => f.endsWith('.js')).reduce((n, f) => n + gzipSync(readFileSync(f)).length, 0)
const html = readFileSync(join(dist, 'index.html'), 'utf8')
const inlineJs = [...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].reduce((n, m) => n + gzipSync(m[1]).length, 0)
check(js + inlineJs <= 30 * 1024, `client JS ${((js + inlineJs) / 1024).toFixed(1)} KB gz (≤30)`)
const effects = files.filter((f) => /grain|fibre/.test(f)).reduce((n, f) => n + statSync(f).size, 0)
const inlinedPng = [...html.matchAll(/data:image\/png;base64,([A-Za-z0-9+/=]+)/g)].reduce((n, m) => n + (m[1].length * 3) / 4, 0)
check(effects + inlinedPng <= 30 * 1024, `effect assets ${((effects + inlinedPng) / 1024).toFixed(1)} KB (≤30; grain + fibre tiles)`)

// 2. Contrast at the lightest pixel under hero text.
const TYPES = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.png': 'image/png', '.woff2': 'font/woff2', '.svg': 'image/svg+xml', '.jpg': 'image/jpeg' }
// Serve with the production CSP from _headers, so an inline script or third-party asset fails here, not in Cloudflare.
const csp = (readFileSync(join(dist, '_headers'), 'utf8').match(/Content-Security-Policy:\s*(.+)/) ?? [])[1]
const server = createServer((req, res) => {
  let p = join(dist, decodeURIComponent(new URL(req.url, 'http://x').pathname))
  if (!extname(p)) p = join(p, 'index.html')
  if (!existsSync(p)) { res.writeHead(404); return res.end() }
  res.writeHead(200, { 'content-type': TYPES[extname(p)] ?? 'application/octet-stream', ...(csp ? { 'content-security-policy': csp } : {}) }); res.end(readFileSync(p))
}).listen(0, '127.0.0.1')
await new Promise((r) => server.once('listening', r))
const base = `http://127.0.0.1:${server.address().port}`
const lum = ([r, g, b]) => [r, g, b].map((c) => c / 255).map((c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4)).reduce((s, c, i) => s + c * [0.2126, 0.7152, 0.0722][i], 0)
const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05) }
const executablePath = [process.env.BROWSER_PATH, 'C:/Program Files/Google/Chrome/Application/chrome.exe', '/usr/bin/google-chrome', '/usr/bin/chromium'].find((p) => p && existsSync(p))
const browser = await chromium.launch({ executablePath })
const thirdParty = new Set()
const cspErrors = []
for (const [w, h, tag] of [[1440, 900, 'desktop'], [390, 844, 'phone']]) {
  const page = await browser.newPage({ viewport: { width: w, height: h }, reducedMotion: 'reduce' })
  page.on('request', (r) => { if (!r.url().startsWith(base) && !r.url().startsWith('data:')) thirdParty.add(r.url()) })
  page.on('console', (m) => { if (/Content Security Policy/i.test(m.text())) cspErrors.push(m.text().slice(0, 120)) })
  await page.goto(base + '/', { waitUntil: 'networkidle' })
  await page.evaluate(() => document.fonts.ready)
  const targets = await page.evaluate(() => {
    const sel = '.r-grain h1, .r-grain h2, .r-grain p, .r-grain .r-link-on-dark'
    return [...document.querySelectorAll(sel)].filter((el) => el.getBoundingClientRect().width > 0).map((el, i) => {
      el.setAttribute('data-audit', String(i))
      const r = el.getBoundingClientRect()
      return { i, label: `${el.closest('section, div.band')?.className.split(' ').at(-1)} ${el.tagName.toLowerCase()} "${el.textContent.trim().slice(0, 28)}"`, color: getComputedStyle(el).color, opacity: getComputedStyle(el).opacity, box: { x: r.x, y: r.y + scrollY, width: r.width, height: r.height } }
    })
  })
  await page.addStyleTag({ content: '[data-audit], [data-audit] * { color: transparent !important; text-decoration-color: transparent !important; }' })
  let worst = Infinity, worstLabel = ''
  for (const t of targets) {
    const png = await page.screenshot({ clip: t.box, fullPage: true })
    const { data, info } = await sharp(png).raw().toBuffer({ resolveWithObject: true })
    let max = [0, 0, 0], maxL = -1
    for (let p = 0; p < data.length; p += info.channels) {
      const px = [data[p], data[p + 1], data[p + 2]]; const l = lum(px)
      if (l > maxL) { maxL = l; max = px }
    }
    const [r, g, b, a = 1] = t.color.match(/[\d.]+/g).map(Number)
    const alpha = a * Number(t.opacity)
    const fg = [r, g, b].map((c, k) => Math.round(c * alpha + max[k] * (1 - alpha)))   // text colour as rendered over that pixel
    const cr = ratio(fg, max)
    if (cr < worst) { worst = cr; worstLabel = t.label }
  }
  check(worst >= 4.5, `${tag}: lowest text contrast on effect surfaces ${worst.toFixed(2)}:1 at the lightest pixel (≥4.5) — ${worstLabel}`)
  await page.close()
}
// The motion script must load and run under the CSP: after scrolling past the hero the header must be sticky.
{
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } })
  page.on('console', (m) => { if (/Content Security Policy/i.test(m.text())) cspErrors.push(m.text().slice(0, 120)) })
  await page.goto(base + '/', { waitUntil: 'networkidle' })
  await page.mouse.wheel(0, 1400); await page.waitForTimeout(600)
  const stuck = await page.evaluate(() => document.querySelector('[data-header]')?.classList.contains('is-stuck'))
  check(stuck === true, `motion.js runs under the CSP (header sticks after the hero)`)
  await page.close()
}
check(cspErrors.length === 0, `CSP violations: ${cspErrors.length ? cspErrors.join(' | ') : 'none'}`)
check(thirdParty.size === 0, `third-party requests: ${thirdParty.size ? [...thirdParty].join(', ') : 'none'}`)
await browser.close(); server.close()
process.exit(failures ? 1 : 0)
