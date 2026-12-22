// Builds one self-contained HTML file holding four fixed-size frames (A and B, 1440 and 390) with images and text as separate layers, for Figma's HTML import.
import { chromium } from 'playwright'; import { pathToFileURL, fileURLToPath } from 'url'; import path from 'path'; import fs from 'fs';
const out = process.argv[2], site = path.resolve(process.argv[3] || path.join(path.dirname(fileURLToPath(import.meta.url)), '../site')); const b = await chromium.launch({ channel: 'chrome', args: ['--allow-file-access-from-files'] });
const uri = f => `data:image/${f.endsWith('webp') ? 'webp' : f.endsWith('png') ? 'png' : 'jpeg'};base64,` + fs.readFileSync(f).toString('base64'); let html = '';
for (const [file, name] of [['index.html', 'Home hero, wall with signs']]) for (const [w, h] of [[1440, 900], [390, 844]]) {
  const p = await b.newPage({ viewport: { width: w, height: h } }); await p.goto(pathToFileURL(path.join(site, file)).href); await p.waitForLoadState('networkidle'); await p.waitForTimeout(500);
  const L = await p.evaluate(() => {
    const R = r => [r.left, r.top, r.width, r.height], paint = { pGreen: '#185C42', pCream: '#EFE3C8', pRed: '#B02812', pGold: '#F2A93B' }, o = { img: [], box: [], text: [], path: [] };
    [...document.querySelectorAll('img')].filter(i => i.getClientRects().length).forEach(i => o.img.push([i.currentSrc.split('/').pop(), ...R(i.getBoundingClientRect())]));
    const svg = [...document.querySelectorAll('.wall svg')].find(e => e.getClientRects().length), col = f => f[0] === '#' ? f : paint['p' + f.match(/#[ap](\w+)/)[1].replace(/^./, c => c.toUpperCase())]; if (svg) { const r = svg.getBoundingClientRect(); o.svg = R(r); o.vb = svg.getAttribute('viewBox'); svg.querySelectorAll(':scope>path').forEach(q => o.path.push([q.getAttribute('d'), col(q.getAttribute('stroke')), q.getAttribute('stroke-width')])); }
    const nav = document.querySelector('nav'), nb = getComputedStyle(nav).backgroundColor; if (nb !== 'rgba(0, 0, 0, 0)') o.box.push(['Nav', ...R(nav.getBoundingClientRect()), nb, 0]);
    const bt = document.querySelector('.btn'), bc = getComputedStyle(bt); o.box.push(['Button', ...R(bt.getBoundingClientRect()), bc.backgroundColor, parseFloat(bc.borderRadius)]);
    const lg = document.querySelector('.logo svg'); if (lg) o.logo = [lg.outerHTML, ...R(lg.getBoundingClientRect())];
    const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n; while (n = walk.nextNode()) {
      const e = n.parentElement; if (!n.data.trim() || e.closest('script,style,.sign')) continue; const s = getComputedStyle(e); if (s.display === 'none' || !e.getClientRects().length) continue;
      const inSvg = e.namespaceURI.includes('svg'), lines = []; const rg = document.createRange();
      for (let i = 0; i < n.data.length; i++) { rg.setStart(n, i); rg.setEnd(n, i + 1); const c = rg.getBoundingClientRect(); if (!c.width) { if (lines.length) lines.at(-1).t += n.data[i]; continue; } const l = lines.at(-1); if (l && Math.abs(l.y - c.top) < 4) { l.t += n.data[i]; l.r = c.right; } else lines.push({ t: n.data[i], x: c.left, y: c.top, r: c.right, h: c.height }); }
      const k = inSvg ? svg.getBoundingClientRect().width / svg.viewBox.baseVal.width : 1, m = inSvg && col(e.getAttribute('fill')), fam = s.fontFamily.split(',')[0].replace(/"/g, '');
      lines.forEach(l => o.text.push({ ...l, t: l.t.trim(), fs: parseFloat(s.fontSize) * k, fw: s.fontWeight, st: s.fontStretch, ls: s.letterSpacing, col: m ? m : s.color === 'rgba(0, 0, 0, 0)' ? '#185C42' : s.color, fam, ul: s.textDecorationLine.includes('underline') }));
    } return o; });
  const pos = (x, y, W, H) => `position:absolute;left:${x.toFixed(2)}px;top:${y.toFixed(2)}px;width:${W.toFixed(2)}px;height:${H.toFixed(2)}px;`, vis = l => l.x < w && l.r > 0;
  const fam = (f, t) => /[\u0C80-\u0CFF]/.test(t) ? 'Anek Kannada' : /[\u0900-\u097F]/.test(t) ? 'Anek Devanagari' : f === 'Anek' ? 'Anek Latin' : f === 'Shoulders' ? 'Big Shoulders' : 'Archivo';
  const img = i => `<img alt="${i[0]}" style="${pos(...i.slice(1))}" src="${uri(path.join(site, 'public/img', i[0]))}">`;
  html += `<section class="frame" data-name="${name} ${w}" aria-label="${name} ${w}" style="position:relative;overflow:hidden;width:${w}px;height:${h}px;margin-bottom:80px;background:${'#D8CCB6'}">` + img(L.img[0])
    + (L.svg ? `<svg viewBox="${L.vb}" style="${pos(...L.svg)}">${L.path.map(q => `<path d="${q[0]}" fill="none" stroke="${q[1]}" stroke-width="${q[2]}" stroke-linejoin="round"/>`).join('')}</svg>` : '') + L.img.slice(1).map(img).join('')
    + L.box.map(q => `<div style="${pos(...q.slice(1, 5))}background:${q[5]};border-radius:${q[6]}px"></div>`).join('') + (L.logo ? `<div style="${pos(...L.logo.slice(1))}">${L.logo[0]}</div>` : '')
    + L.text.filter(vis).map(l => `<div style="position:absolute;white-space:nowrap;font-variant-numeric:tabular-nums;left:${l.x.toFixed(2)}px;top:${(l.y + (/[\u0900-\u0CFF]/.test(l.t) ? 3 : 0)).toFixed(2)}px;height:${l.h.toFixed(2)}px;line-height:${l.h.toFixed(2)}px;font-family:'${fam(l.fam, l.t)}';font-size:${l.fs.toFixed(2)}px;font-weight:${l.fw};font-stretch:${l.st};letter-spacing:${l.ls};color:${l.col};${l.ul ? 'text-decoration:underline;text-underline-offset:6px;' : ''}">${l.t}</div>`).join('') + '</section>';
  await p.close();
}
const F = [['Anek Latin', 'AnekLatin'], ['Anek Kannada', 'AnekKannada'], ['Anek Devanagari', 'AnekDevanagari'], ['Big Shoulders', 'BigShoulders'], ['Archivo', 'Archivo']].map(([n, f]) => `@font-face{font-family:'${n}';src:url(data:font/ttf;base64,${fs.readFileSync(path.join(site, 'public/fonts', f + '.ttf')).toString('base64')});font-weight:100 900;font-stretch:62% 125%}`).join('');
fs.writeFileSync(out, `<!doctype html><meta charset="utf-8"><title>Ripple hero directions</title><style>${F}*{margin:0;box-sizing:border-box}img,svg{display:block}</style>${html}`);
const q = await b.newPage({ viewport: { width: 1440, height: 900 } }); await q.goto(pathToFileURL(out).href); await q.waitForTimeout(800); await q.screenshot({ path: out.replace('.html', '.png'), fullPage: true }); await b.close(); console.log((fs.statSync(out).size / 1e6).toFixed(1), 'MB');
