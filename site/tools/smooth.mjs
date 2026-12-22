// How smooth the scroll is, on a laptop and on a phone with its processor slowed four times. node smooth.mjs <url>
import { chromium } from 'playwright-core'
const b = await chromium.launch({ channel: 'chrome' })
for (const [w, h, cpu] of [[1440, 900, 1], [390, 844, 4]]) {
  const m = w < 500, c = await b.newContext({ viewport: { width: w, height: h }, isMobile: m, hasTouch: m, deviceScaleFactor: m ? 2 : 1 }), p = await c.newPage(), s = await c.newCDPSession(p), lost = []
  p.on('response', (r) => r.status() >= 400 && lost.push(r.url().split('/').slice(-2).join('/')))
  await p.goto(process.argv[2], { waitUntil: 'load' }); await p.waitForTimeout(6000); await s.send('Emulation.setCPUThrottlingRate', { rate: cpu })
  const r = await p.evaluate(async () => {
    const long = []; new PerformanceObserver((l) => l.getEntries().forEach((e) => long.push(Math.round(e.duration) + 'ms at ' + (['how', 'reports', 'message', 'ca', 'facts', 'limits', 'pilot'].filter((i) => document.getElementById(i).getBoundingClientRect().top < innerHeight).pop() || 'film') + ' ' + e.scripts.map((q) => (q.invoker + ' ' + q.sourceFunctionName).slice(-60) + ' ' + Math.round(q.duration)).slice(0, 2)))).observe({ type: 'long-animation-frame' })
    const t = [], end = document.documentElement.scrollHeight - innerHeight, take = document.querySelector('#take').offsetHeight - innerHeight, T = 14000; let a = performance.now(); const z = a
    await new Promise((done) => { const f = (n) => { t.push([n - a, scrollY < take]); a = n; const k = (n - z) / T; scrollTo({ top: end * Math.min(1, k), behavior: 'instant' }); k < 1 ? requestAnimationFrame(f) : done() }; requestAnimationFrame(f) })
    const of = (x) => { const d = x.map((v) => v[0]).sort((p, q) => p - q); return { frames: d.length, middle: +d[d.length >> 1].toFixed(1), slowest5pc: +d[d.length * .95 | 0].toFixed(1), worst: Math.round(d.at(-1)), over50ms: d.filter((v) => v > 50).length } }
    return { film: of(t.slice(2).filter((v) => v[1])), rest: of(t.slice(2).filter((v) => !v[1])), long: long.filter((x) => parseInt(x) > 110), memoryMB: Math.round(performance.memory.usedJSHeapSize / 1e6) }
  })
  console.log(w, JSON.stringify(r), 'missing files', lost.length); await c.close()
}
await b.close()
