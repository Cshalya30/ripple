// The part of the opening that goes inside the factory: a picture at each stop, which labels are up, and whether any of them touch or leave the screen.
// node inside_check.mjs <url> <out> <widthxheight,...> <hundredths of a screen,...>
import { chromium } from 'playwright-core'
import fs from 'node:fs'
const [url, out, sizes = '1440x900,390x844', stops = '240,300,340,380,420,455,515,580,617,650,700,760'] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true })
const b = await chromium.launch({ channel: 'chrome' })
await Promise.all(sizes.split(',').map(async (z) => {
  const [w, h] = z.split('x').map(Number), m = w < 761, p = await (await b.newContext({ viewport: { width: w, height: h }, isMobile: m, hasTouch: m, deviceScaleFactor: m ? 2 : 1 })).newPage(), bad = []
  p.on('pageerror', (e) => bad.push(e.message)); p.on('response', (r) => r.status() >= 400 && bad.push(`${r.status()} ${r.url()}`))
  if (process.env.FILM) await p.route('**/film/**', (r) => r.fulfill({ path: process.env.FILM + new URL(r.request().url()).pathname.replace('/film', '') })) // try a film that is not on the site yet
  await p.goto(url, { waitUntil: 'load' }); await p.waitForSelector('.flying', { timeout: 15000 }); await p.waitForTimeout(3500)
  for (const s of stops.split(',').map(Number)) {
    await p.evaluate((y) => scrollTo({ top: (y / 100) * innerHeight, behavior: 'instant' }), s); await p.waitForTimeout(1500)
    const r = await p.evaluate(() => {
      const up = [...document.querySelectorAll('.pin')].filter((e) => +getComputedStyle(e).opacity > .5).map((e) => ({ t: e.innerText.replace(/\n+/g, ' / '), b: e.querySelector('div').getBoundingClientRect() })), li = [...document.querySelectorAll('.beats li[data-up]:not(.told) > *, .head[data-up] > *')].map((e) => { const r = document.createRange(); r.selectNodeContents(e); return { t: 'words', b: r.getBoundingClientRect() } }), all = [...up, ...li, { t: 'note', b: document.querySelector('.hero>.fine').getBoundingClientRect() }], o = []
      all.forEach((a, i) => { if (a.b.left < 6 || a.b.right > innerWidth - 6 || a.b.top < 60 && a.t !== 'words' || a.b.bottom > innerHeight - 4) o.push('off screen: ' + a.t); all.slice(i + 1).forEach((c) => { if (a.t + c.t !== 'wordswords' && a.b.left < c.b.right && c.b.left < a.b.right && a.b.top < c.b.bottom && c.b.top < a.b.bottom) o.push(`touch: ${a.t} + ${c.t}`) }) })
      return [document.querySelector('#hero').dataset.now, up.map((u) => u.t), o]
    })
    console.log(z, s, JSON.stringify(r)); await p.screenshot({ path: `${out}/${w}-${String(s).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 88 })
  }
  console.log(z, 'errors', bad.slice(0, 4))
}))
await b.close()
