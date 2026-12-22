// Contrast of every line in the plain sections and the footer, against the real pixels behind it.
import { chromium } from 'playwright-core'
const b = await chromium.launch({ channel: 'chrome' })
await Promise.all([1440, 820, 390].map(async (w) => {
  const p = await b.newPage({ viewport: { width: w, height: 900 }, reducedMotion: 'reduce' }); await p.goto(process.argv[2], { waitUntil: 'networkidle' }); let n = 0, low = 99; const bad = []
  for (const id of ['reports', 'facts', 'limits', 'pilot']) {
    const T = await p.evaluate((id) => { const o = document.getElementById(id).getBoundingClientRect(), w = document.createTreeWalker(document.getElementById(id), NodeFilter.SHOW_TEXT), out = []; while (w.nextNode()) { const e = w.currentNode.parentElement, s = getComputedStyle(e); if (!w.currentNode.textContent.trim() || e.closest('script,svg,.sr') || s.color.endsWith(', 0)')) continue; const g = document.createRange(); g.selectNodeContents(w.currentNode); const r = g.getBoundingClientRect(); if (r.width > 1) out.push({ t: w.currentNode.textContent.trim().slice(0, 30), r: [r.left - o.left, r.top - o.top, r.width, r.height], c: s.color, big: parseFloat(s.fontSize) >= 24 }) } return out }, id)
    await p.addStyleTag({ content: `#${id} *{color:transparent!important;text-decoration-color:transparent!important}` }); const png = (await p.locator('#' + id).screenshot()).toString('base64')
    const R = await p.evaluate(async ([T, png]) => { const im = new Image(); im.src = 'data:image/png;base64,' + png; await im.decode(); const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const x = c.getContext('2d'); x.drawImage(im, 0, 0); const l = (a) => { const [r, g, b] = a.map((v) => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); return .2126 * r + .7152 * g + .0722 * b }
      return T.map((t) => { const L = l(t.c.match(/[\d.]+/g).slice(0, 3).map(Number)), d = x.getImageData(...t.r.map(Math.round)).data, q = []; for (let i = 0; i < d.length; i += 28) { const B = l([d[i], d[i + 1], d[i + 2]]); q.push((Math.max(L, B) + .05) / (Math.min(L, B) + .05)) } q.sort((a, b) => a - b); return [+q[q.length * .1 | 0].toFixed(1), t.big ? 3 : 4.5, t.t] }) }, [T, png])
    for (const [v, need, t] of R) { n++; low = Math.min(low, v); if (v < need) bad.push(`${id} ${v} ${t}`) }
  }
  console.log(w, n, 'texts, lowest', low, bad.length ? bad : 'all ok')
})); await b.close()
