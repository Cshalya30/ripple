// Measures every section against the rules that can be measured. node audit.mjs <url> <out dir> [perf]
import { chromium } from 'playwright'
import fs from 'node:fs'
const [url, out, mode] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true })
const b = await chromium.launch({ channel: 'chrome' }), SIZES = [[1440, 900], [1365, 630], [390, 844]]
const look = () => {
  const vis = (e) => { const s = getComputedStyle(e), r = e.getBoundingClientRect(); return s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > .05 && r.width > 1 && r.height > 1 && !e.closest('.sr,[hidden]') }
  const name = (e) => (e.getAttribute('aria-label') || e.textContent || e.tagName).trim().slice(0, 42)
  return [...document.querySelectorAll('body > header, body > section, body > footer, body > main > *, astro-island > section')].filter((s) => s.id || s.className).map((s) => {
    const r = s.getBoundingClientRect(), res = { id: s.id || s.className, h: Math.round(r.height), small: [], target: [], clip: [], sizes: {}, wide: [] }
    const w = document.createTreeWalker(s, NodeFilter.SHOW_TEXT)
    while (w.nextNode()) {
      const t = w.currentNode, e = t.parentElement; if (!t.textContent.trim() || !vis(e) || e.closest('script,style,defs')) continue
      const svg = e.closest('svg'), k = svg?.viewBox?.baseVal?.width ? svg.getBoundingClientRect().width / svg.viewBox.baseVal.width : 1, px = parseFloat(getComputedStyle(e).fontSize) * k
      const key = Math.round(px * 10) / 10; res.sizes[key] = (res.sizes[key] || 0) + 1; if (px < 14) res.small.push(`${key} ${t.textContent.trim().slice(0, 30)}`)
      const g = document.createRange(); g.selectNodeContents(t); const q = g.getBoundingClientRect(); if (q.right > innerWidth + 1 || q.left < -1) res.clip.push(t.textContent.trim().slice(0, 30))
      const cs = getComputedStyle(e); if (!svg && cs.display !== 'inline' && q.width / (px * .46) > 80 && t.textContent.length > 90) res.wide.push(Math.round(q.width / (px * .46)) + 'ch ' + t.textContent.trim().slice(0, 24))
    }
    for (const e of s.querySelectorAll('a,button,input,select,summary')) { if (!vis(e)) continue; const q = e.getBoundingClientRect(); if (Math.min(q.width, q.height) < 44) res.target.push(`${Math.round(q.width)}x${Math.round(q.height)} ${name(e)}`) }
    return res
  })
}
const page = async (w, h, extra = {}) => { const c = await b.newContext({ viewport: { width: w, height: h }, reducedMotion: 'reduce', ...extra }); return c.newPage() }
const rep = {}
if (mode !== 'perf') {
  await Promise.all(SIZES.map(async ([w, h]) => { const p = await page(w, h); await p.goto(url, { waitUntil: 'networkidle' }); await p.waitForTimeout(600); rep[w] = await p.evaluate(look) }))
  const p = await page(1440, 900); await p.goto(url, { waitUntil: 'networkidle' })
  rep.page = await p.evaluate(() => ({ title: document.title, lang: document.documentElement.lang, desc: !!document.querySelector('meta[name=description]'), og: !!document.querySelector('meta[property="og:title"]'), main: document.querySelectorAll('main').length, skip: !!document.querySelector('a[href="#main"],a.skip'), heads: [...document.querySelectorAll('h1,h2,h3')].map((e) => e.tagName + ' ' + e.textContent.slice(0, 34)), noAlt: [...document.images].filter((i) => !i.hasAttribute('alt')).length, noSize: [...document.images].filter((i) => !i.getAttribute('width')).length }))
  // every stop on the Tab key must show a ring
  rep.focus = []; for (let i = 0; i < 60; i++) { await p.keyboard.press('Tab'); const f = await p.evaluate(() => { const e = document.activeElement, s = getComputedStyle(e), r = e.getBoundingClientRect(); return e === document.body ? null : { n: (e.getAttribute('aria-label') || e.textContent || e.id).trim().slice(0, 30), ring: s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) >= 2, seen: r.bottom > 0 && r.top < innerHeight } }); if (!f) break; rep.focus.push(f) }
  // text spacing (WCAG 1.4.12) and reflow at 320
  const z = await page(320, 640); await z.goto(url, { waitUntil: 'networkidle' }); rep.reflow = await z.evaluate(() => document.documentElement.scrollWidth - innerWidth)
  await p.addStyleTag({ content: '*{letter-spacing:.12em!important;word-spacing:.16em!important;line-height:1.5!important}' }); await p.waitForTimeout(300)
  rep.spacing = (await p.evaluate(look)).flatMap((s) => s.clip.map((c) => s.id + ': ' + c))
  // no script at all
  const c = await b.newContext({ javaScriptEnabled: false, viewport: { width: 390, height: 844 } }), n = await c.newPage(); await n.goto(url); rep.noScript = await n.evaluate(() => document.body.innerText.length); await n.screenshot({ path: `${out}/noscript.png`, fullPage: true })
} else for (const [w, h, cpu] of [[390, 844, 4], [1440, 900, 1]]) {
  const p = await page(w, h, { reducedMotion: 'no-preference', deviceScaleFactor: w < 500 ? 3 : 1, hasTouch: w < 500, isMobile: w < 500 }), s = await p.context().newCDPSession(p)
  await s.send('Network.enable'); await s.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 1.6e6 / 8, uploadThroughput: 750e3 / 8 }); await s.send('Emulation.setCPUThrottlingRate', { rate: cpu })
  let bytes = 0; const big = []; s.on('Network.loadingFinished', (e) => { bytes += e.encodedDataLength; big.push([e.requestId, e.encodedDataLength]) }); const names = {}; s.on('Network.responseReceived', (e) => { names[e.requestId] = e.response.url })
  await p.addInitScript(() => { window.__v = { cls: 0, inp: 0, lcp: 0 }; new PerformanceObserver((l) => l.getEntries().forEach((e) => { __v.lcp = e.startTime; __v.el = (e.element?.className || e.element?.tagName) + ' ' + (e.url || '').split('/').pop() })).observe({ type: 'largest-contentful-paint', buffered: true }); new PerformanceObserver((l) => l.getEntries().forEach((e) => { if (!e.hadRecentInput) __v.cls += e.value })).observe({ type: 'layout-shift', buffered: true }); new PerformanceObserver((l) => l.getEntries().forEach((e) => { if (e.interactionId) __v.inp = Math.max(__v.inp, e.duration) })).observe({ type: 'event', durationThreshold: 16, buffered: true }) })
  await p.goto(url, { waitUntil: 'load' }); const first = bytes; await p.waitForTimeout(1500); const fcp = await p.evaluate(() => performance.getEntriesByName('first-contentful-paint')[0]?.startTime)
  const at = await p.evaluate(() => ({ ...__v })); const f = big.sort((a, c) => c[1] - a[1]).slice(0, 6).map(([i, n]) => `${(names[i] || '').split('/').pop()} ${Math.round(n / 1024)}K`)
  await s.send('Network.emulateNetworkConditions', { offline: false, latency: 0, downloadThroughput: -1, uploadThroughput: -1 })
  for (const q of ['#signs button', '#show', '#ca .up', '#message .ans']) { const e = p.locator(q).first(); await e.scrollIntoViewIfNeeded(); await p.waitForTimeout(500); await e.click({ timeout: 4000, force: true }).catch((x) => console.log('no click', q, x.message.split('\n')[0])); await p.waitForTimeout(400) }
  const v = await p.evaluate(() => __v); rep['perf' + w] = { fcp: Math.round(fcp), lcp: Math.round(at.lcp), what: at.el, cls: +v.cls.toFixed(3), inp: v.inp, firstKB: Math.round(first / 1024), biggest: f }
}
await b.close(); fs.writeFileSync(`${out}/audit${mode ? '-' + mode : ''}.json`, JSON.stringify(rep, null, 1)); console.log(JSON.stringify(rep, null, 1))
