// One still per section at the three audit sizes, plus the first screen. node sections.mjs <url> <out dir> [motion]
import { chromium } from 'playwright'
import fs from 'node:fs'
const [url, out, motion] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true })
const b = await chromium.launch({ channel: 'chrome' })
await Promise.all([[1440, 900], [1365, 630], [390, 844]].map(async ([w, h]) => {
  const p = await b.newPage({ viewport: { width: w, height: h }, reducedMotion: motion ? 'no-preference' : 'reduce' }); await p.goto(url, { waitUntil: 'networkidle' }); await p.waitForTimeout(700)
  await p.screenshot({ path: `${out}/${w}-0first.jpg`, quality: 82, type: 'jpeg' })
  const ids = await p.evaluate(() => [...document.querySelectorAll('header.hero,section[id],footer[id]')].map((e) => e.id))
  for (const [i, id] of ids.entries()) { const e = p.locator('#' + id); await e.scrollIntoViewIfNeeded(); await p.waitForTimeout(500); await e.screenshot({ path: `${out}/${w}-${i + 1}${id}.jpg`, quality: 82, type: 'jpeg' }) }
}))
await b.close()
