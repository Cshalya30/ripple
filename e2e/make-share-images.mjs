// Renders the social preview (1200x630) and the PNG icons from inline SVG using the installed Chrome.
// Usage (from e2e/, where playwright-core is installed): node make-share-images.mjs ../frontend/public
import { launchBrowser } from './browser.mjs'
import fs from 'node:fs'
import path from 'node:path'

const out = path.resolve(process.argv[2] || '../frontend/public')
const font = fs.readFileSync(new URL('../frontend/node_modules/@fontsource-variable/anek-latin/files/anek-latin-latin-standard-normal.woff2', import.meta.url)).toString('base64')
const RIPPLE = 'M1 19h9c3.6 0 4.6-11 9.2-11S24 13 29 13M1 25.5h28'
const mark = (size) => `<svg xmlns="http://www.w3.org/2000/svg" width="${size}" height="${size}" viewBox="0 0 32 32"><rect width="32" height="32" rx="5" fill="#0B2E22"/><g transform="translate(4 3) scale(.8)" fill="none" stroke="#F6EFDF" stroke-width="3.6"><path d="${RIPPLE}"/></g></svg>`

// The figures are the sample factory's, the same as on the website and in the app, and the picture says so.
const og = `<html><head><style>@font-face{font-family:Anek;src:url(data:font/woff2;base64,${font});font-weight:100 800;font-stretch:75% 125%}
body{margin:0;width:1200px;height:630px;background:#F6EFDF;color:#0B2E22;font-family:Anek;position:relative;overflow:hidden}div{position:absolute;left:72px}</style></head><body>
<div style="top:56px;display:flex;align-items:center;gap:16px;font-size:48px;font-weight:800;font-stretch:80%"><svg width="58" height="52" viewBox="0 0 30 28" fill="none" stroke="#0B2E22" stroke-width="3.4"><path d="${RIPPLE}"/></svg>Ripple</div>
<div style="top:158px;width:900px;font-size:92px;line-height:.98;font-weight:800;font-stretch:78%;letter-spacing:-1.5px">See the day your<br>bank limit breaks.</div>
<div style="top:366px;width:640px;font-size:31px;line-height:1.35">Then see three ways out: Cash, Chase or Hold.</div>
<svg style="position:absolute;left:0;top:420px" width="1200" height="210" fill="none"><path d="M0 60H1200" stroke="#0B2E22" stroke-width="5"/><path d="M0 128H330V98H640V60" stroke="#14503B" stroke-width="9"/><path d="M640 60V18H820V60Z" fill="#A92B17" fill-opacity=".16"/><path d="M640 64V18H820V64" stroke="#A92B17" stroke-width="9"/><path d="M820 60V80H1200" stroke="#14503B" stroke-width="9"/></svg>
<div style="left:850px;top:424px;font-size:30px;font-weight:700;color:#A92B17">\u20b91,39,550 over</div><div style="top:578px;font-size:22px">Sample factory, sample figures</div></body></html>`

const browser = await launchBrowser()
const shot = async (html, w, h, file) => {
  const page = await browser.newPage({ viewport: { width: w, height: h } })
  await page.setContent(html)
  await page.evaluate(() => document.fonts.ready)
  await page.screenshot({ path: path.join(out, file), clip: { x: 0, y: 0, width: w, height: h } })
  await page.close()
}
await shot(og, 1200, 630, 'og-image.png')
await shot(`<html><body style="margin:0">${mark(180)}</body></html>`, 180, 180, 'apple-touch-icon.png')
await shot(`<html><body style="margin:0">${mark(32)}</body></html>`, 32, 32, 'favicon-32.png')
await browser.close()
fs.writeFileSync(path.join(out, 'favicon.svg'), mark(32).replace(' width="32" height="32"', '') + '\n')
for (const f of ['og-image.png', 'apple-touch-icon.png', 'favicon-32.png']) console.log(f, fs.statSync(path.join(out, f)).size, 'bytes')
