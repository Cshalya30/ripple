// npm run export:board — renders the kraft board's designed still from the same scene code as the live 3D hero, and
// writes public/board/still-A.{avif,webp} (transparent, trimmed, 1200 wide). That still is what visitors see with
// reduced motion, Save-Data, low memory or no WebGL, and before the live scene is ready. Needs Chrome (BROWSER_PATH).
import { execFileSync } from 'node:child_process'
import { existsSync, statSync } from 'node:fs'
import { createServer } from 'node:http'
import { readFile } from 'node:fs/promises'
import { extname, join } from 'node:path'
import { chromium } from 'playwright-core'
import sharp from 'sharp'

const root = new URL('..', import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1')
const outDir = join(root, 'dist-export')
execFileSync(process.execPath, [join(root, 'node_modules', 'astro', 'bin', 'astro.mjs'), 'build', '--outDir', outDir], { cwd: root, stdio: 'inherit', env: { ...process.env, PUBLIC_EXPORT: '1' } })

const TYPES = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.png': 'image/png', '.woff2': 'font/woff2' }
const server = createServer(async (req, res) => {
  let p = join(outDir, decodeURIComponent(new URL(req.url, 'http://x').pathname))
  if (!extname(p)) p = join(p, 'index.html')
  let body
  try { body = await readFile(p) } catch { res.writeHead(404); res.end(); return }
  res.writeHead(200, { 'content-type': TYPES[extname(p)] ?? 'application/octet-stream' })
  res.end(body)
}).listen(0, '127.0.0.1')
await new Promise((r) => server.once('listening', r))

const candidates = [process.env.BROWSER_PATH, 'C:/Program Files/Google/Chrome/Application/chrome.exe', '/usr/bin/google-chrome', '/usr/bin/chromium']
const browser = await chromium.launch({ executablePath: candidates.find((p) => p && existsSync(p)), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] })
const page = await browser.newPage({ viewport: { width: 2400, height: 1400 }, deviceScaleFactor: 1 })
page.on('pageerror', (e) => { console.error(e); process.exitCode = 1 })
await page.goto(`http://127.0.0.1:${server.address().port}/export-board/A/`)
await page.waitForFunction(() => document.documentElement.dataset.ready === '1', null, { timeout: 60000 })
const png = await page.locator('#still').screenshot({ type: 'png', omitBackground: true })
const trimmed = await sharp(png).trim({ threshold: 1 }).resize({ width: 1200 }).png().toBuffer()
const meta = await sharp(trimmed).metadata()
const avif = join(root, 'public', 'board', 'still-A.avif'), webp = join(root, 'public', 'board', 'still-A.webp')
await sharp(trimmed).avif({ quality: 55, effort: 6 }).toFile(avif)
await sharp(trimmed).webp({ quality: 82, alphaQuality: 90, effort: 6 }).toFile(webp)
const kb = (f) => (statSync(f).size / 1024).toFixed(0)
console.log(`board still ${meta.width}×${meta.height}: avif ${kb(avif)} KB · webp ${kb(webp)} KB`)
await browser.close()
server.close()
