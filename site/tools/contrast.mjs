// node contrast.mjs <file.html>...  Measures every line of text against the actual pixels behind it (text hidden, then sampled). Reports the 10th-percentile contrast.
import { chromium } from 'playwright'; import { pathToFileURL } from 'url'; import path from 'path';
const b = await chromium.launch({ channel: 'chrome', args: ['--allow-file-access-from-files'] });
for (const f of process.argv.slice(2)) for (const [w, h] of [[1440, 900], [1365, 630], [390, 844]]) {
  const p = await b.newPage({ viewport: { width: w, height: h } }); await p.goto(pathToFileURL(path.resolve(f)).href); await p.waitForLoadState('networkidle'); await p.waitForTimeout(400);
  const T = await p.evaluate(() => { const paint = { pGreen: 'rgb(20,80,59)', pCream: 'rgb(222,212,190)', pRed: 'rgb(168,34,16)' }, o = [];
    document.querySelectorAll('h1,.copy p,nav a,.act a,.wall text').forEach(e => { const s = getComputedStyle(e), r = e.getBoundingClientRect(); if (!r.width || s.display === 'none' || r.left > innerWidth || r.right < 0) return; const fl = e.namespaceURI.includes('svg') && e.getAttribute('fill'), m = fl && (fl[0] === '#' ? fl : paint['p' + fl.match(/#[ap]?(?:p(?=[A-Z]))?(\w+)/)[1].replace(/^./, c => c.toUpperCase())]); const btn = e.classList.contains('btn');
      o.push({ t: e.textContent.trim().slice(0, 34), r: [r.left, r.top, r.right, r.bottom], c: m ? (m[0] === '#' ? 'rgb(' + [1, 3, 5].map(i => parseInt(m.slice(i, i + 2), 16)).join(',') + ')' : m) : s.color === 'rgba(0, 0, 0, 0)' ? paint.pGreen : s.color, big: r.height > 0 && (parseFloat(s.fontSize) >= 24 || (parseFloat(s.fontSize) >= 18.7 && +s.fontWeight >= 700)), btn }); });
    const st = document.createElement('style'); st.textContent = 'h1,.copy p,nav a,.act a,.wall text{color:transparent!important;fill:transparent!important;background-image:none!important;text-decoration-color:transparent!important}nav svg{opacity:0}'; document.head.append(st); return o; });
  await p.waitForTimeout(300); const png = (await p.screenshot()).toString('base64');
  const R = await p.evaluate(async ([T, png]) => { const im = new Image(); im.src = 'data:image/png;base64,' + png; await im.decode(); const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const x = c.getContext('2d'); x.drawImage(im, 0, 0);
    const l = a => { const [r, g, b] = a.map(v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); return .2126 * r + .7152 * g + .0722 * b; };
    return T.map(t => { const L = l(t.c.match(/[\d.]+/g).slice(0, 3).map(Number)), q = [], X0 = Math.max(0, t.r[0] | 0), Y0 = Math.max(0, t.r[1] | 0), W = Math.min(innerWidth, t.r[2]) - X0 | 0, H = Math.min(innerHeight, t.r[3]) - Y0 | 0; if (W < 2 || H < 2) return null; const d = x.getImageData(X0, Y0, W, H).data; for (let i = 0; i < d.length; i += 28) { const B = l([d[i], d[i + 1], d[i + 2]]); q.push((Math.max(L, B) + .05) / (Math.min(L, B) + .05)); } q.sort((a, b) => a - b); const v = q[q.length * .1 | 0]; return [v < (t.big ? 3 : 4.5) ? 'FAIL' : 'ok', v.toFixed(1), t.t]; }).filter(Boolean); }, [T, png]);
  console.log('\n' + path.basename(f), w); R.forEach(r => console.log(' ', ...r)); await p.close();
}
await b.close();
