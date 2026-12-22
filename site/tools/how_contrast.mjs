// Text contrast in "How it works" against real pixels, in all four states. node how_contrast.mjs <url> [widths]
import { chromium } from 'playwright';
const b = await chromium.launch({ channel: 'chrome', args: ['--allow-file-access-from-files'] }), only = process.argv[3];
await Promise.all([[1440, 900], [1365, 630], [390, 844]].filter(v => !only || only.split(',').includes('' + v[0])).map(async ([w, h]) => {
  const p = await b.newPage({ viewport: { width: w, height: h }, reducedMotion: 'reduce' }); await p.goto(process.argv[2] + '#how'); await p.waitForTimeout(900); let n = 0, worst = 99; const fails = [];
  for (const st of ['guess', 'told', 'max', 'ok']) {
    if (st === 'told') await p.click('#show'); if (st === 'max') await p.click('#own');
    if (st === 'max' || st === 'ok') await p.evaluate(v => { const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set; ['amt', 'days'].forEach((id, i) => { const e = document.getElementById(id); set.call(e, v[i]); e.dispatchEvent(new Event('input', { bubbles: true })) }) }, st === 'max' ? [300000, 16] : [145000, 2]);
    await p.waitForTimeout(400); const T = await p.evaluate(() => { const o = document.querySelector('#how').getBoundingClientRect(), pt = { cream: 'rgb(222,212,190)', red: 'rgb(168,34,16)' }; return [...document.querySelectorAll('#how h2,#how p,#how text,#how .tag,#how label,#how .gold,#how .dot b')].filter(e => e.textContent.trim() && e.getClientRects().length && e.getBoundingClientRect().width > 1).map(e => { const s = getComputedStyle(e), g = document.createRange(); g.selectNodeContents(e); const r = (e.ownerSVGElement ? e : g).getBoundingClientRect(), f = e.ownerSVGElement && s.fill; return { t: e.textContent.trim().slice(0, 30), r: [r.left - o.left, r.top - o.top, r.width, r.height], c: f ? (f.startsWith('url') ? pt[f.match(/_(\w+)/)[1]] : f) : s.color, big: r.height && parseFloat(s.fontSize) >= 24 } }) });
    await p.evaluate(() => { const s = document.createElement('style'); s.id = 'hid'; s.textContent = '#how *{color:transparent!important}#how text{fill:transparent!important}'; document.head.append(s) }); await p.waitForTimeout(250);
    const png = (await p.locator('#how').screenshot()).toString('base64'); await p.evaluate(() => document.querySelector('#hid').remove());
    const R = await p.evaluate(async ([T, png]) => { const im = new Image(); im.src = 'data:image/png;base64,' + png; await im.decode(); const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const x = c.getContext('2d'); x.drawImage(im, 0, 0); const l = a => { const [r, g, b] = a.map(v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); return .2126 * r + .7152 * g + .0722 * b };
      return T.map(t => { const L = l(t.c.match(/[\d.]+/g).slice(0, 3).map(Number)), d = x.getImageData(...t.r.map(Math.round)).data, q = []; for (let i = 0; i < d.length; i += 28) { const B = l([d[i], d[i + 1], d[i + 2]]); q.push((Math.max(L, B) + .05) / (Math.min(L, B) + .05)) } q.sort((a, b) => a - b); return { v: +q[q.length * .1 | 0].toFixed(1), need: t.big ? 3 : 4.5, t: t.t } }) }, [T, png]);
    for (const r of R) { n++; worst = Math.min(worst, r.v); if (r.v < r.need) fails.push(`${st}: ${r.v} ${r.t}`) }
  }
  console.log(w, n, 'texts, lowest', worst, fails.length ? '\n  ' + fails.join('\n  ') : 'all ok');
})); await b.close();
