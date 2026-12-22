// Records about 20 seconds of someone scrolling the page. node film_the_scroll.mjs <url> <folder for frames>   Then join the frames with ffmpeg (list.txt).
import { chromium } from 'playwright-core'
import fs from 'node:fs'
const [url, out] = process.argv.slice(2), b = await chromium.launch({ channel: 'chrome' }), p = await b.newPage({ viewport: { width: 1440, height: 900 } }), s = await p.context().newCDPSession(p)
await p.goto(url, { waitUntil: 'load' }); await p.waitForTimeout(7000)
const at = []; s.on('Page.screencastFrame', (e) => { fs.writeFileSync(`${out}/${String(at.length).padStart(4, '0')}.jpg`, Buffer.from(e.data, 'base64')); at.push(e.metadata.timestamp); s.send('Page.screencastFrameAck', { sessionId: e.sessionId }).catch(() => {}) })
await s.send('Page.startScreencast', { format: 'jpeg', quality: 88, everyNthFrame: 1 })
// stops: where to be, how long to take, how long to rest, and what to press on arrival
const top = (q) => p.evaluate((q) => { const e = document.querySelector(q); return e.getBoundingClientRect().top + scrollY }, q), take = await p.evaluate(() => document.querySelector('#take').offsetHeight - innerHeight)
const go = async (y, ms) => p.evaluate(([y, ms]) => new Promise((d) => { const a = scrollY, z = performance.now(), f = (n) => { const k = Math.min(1, (n - z) / ms), e = ms > 4000 ? k : k < .5 ? 2 * k * k : 1 - (2 - 2 * k) ** 2 / 2; scrollTo({ top: a + (y - a) * e, behavior: 'instant' }); k < 1 ? requestAnimationFrame(f) : d() }; requestAnimationFrame(f) }), [y, ms])
await p.waitForTimeout(700); await go(take, 6200); await p.waitForTimeout(800); await p.evaluate(() => document.querySelector('#show').click()); await p.waitForTimeout(1900)
await go(await top('#reports'), 1300); await p.waitForTimeout(500); await go(await top('#message'), 1300); await p.waitForTimeout(300); await p.evaluate(() => document.querySelector('.ans[data-a=hold]').click()); await p.waitForTimeout(1300)
await go(await top('#ca'), 1300); await p.waitForTimeout(700); await go(await top('#facts'), 1000); await p.waitForTimeout(600); await go(await p.evaluate(() => document.documentElement.scrollHeight), 1500); await p.waitForTimeout(700)
await s.send('Page.stopScreencast'); await b.close()
fs.writeFileSync(`${out}/list.txt`, at.map((t, i) => `file '${String(i).padStart(4, '0')}.jpg'\nduration ${((at[i + 1] ?? t + .3) - t).toFixed(4)}`).join('\n')); console.log(at.length, 'frames', (at.at(-1) - at[0]).toFixed(1), 's')
