// Paints the four enamel boards in the browser so Kannada and Devanagari shape correctly.
import { chromium } from 'playwright'; import path from 'path'; import { pathToFileURL } from 'url';
const root = path.resolve(import.meta.dirname, '..'), f = n => pathToFileURL(`${root}/site/public/fonts/${n}.ttf`).href;
const B = [['1', 'ಪಾವತಿ ತಡ', 'भुगतान लेट', 'PAYMENT LATE', '₹1,45,000, 12 DAYS'], ['2', 'ಸ್ಟೀಲ್‌ಗೆ ಹಣ ಬೇಕು', 'स्टील का पैसा देना है', 'STEEL DUE', '₹3,20,000'],
  ['3', 'ಕಾದರೆ: ಆರ್ಡರ್ ತಡ', 'रुके तो: ऑर्डर लेट', 'ORDER SLIPS', '2 DAYS', 'WAIT:'], ['4', 'ಕೊಂಡರೆ: ಮಿತಿ ಮೀರುತ್ತದೆ', 'खरीदा तो: लिमिट पार', 'LIMIT CROSSED', '₹1,39,550 SHORT', 'BUY:']];
const b = await chromium.launch({ channel: 'chrome', args: ['--allow-file-access-from-files'] }), p = await b.newPage({ viewport: { width: 1600, height: 1040 } });
await p.goto(pathToFileURL(`${root}/tools/blank.html`).href);
for (const [n, kn, hi, en, sub, verb] of B) {
  const red = n === '4', bg = red ? '#A92B17' : '#F1E7CF', fg = red ? '#FBF1DC' : '#123C2D', w = en.length > 11 ? 74 : 92;
  await p.setContent(`<style>@font-face{font-family:K;src:url(${f('AnekKannada')});font-weight:100 800;font-stretch:75% 125%}@font-face{font-family:D;src:url(${f('AnekDevanagari')});font-weight:100 800;font-stretch:75% 125%}@font-face{font-family:B;src:url(${f('BigShoulders')});font-weight:100 900}
  *{margin:0;box-sizing:border-box}body{width:1600px;height:1040px;background:${bg};color:${fg};position:relative;overflow:hidden;text-align:center}
  .in{position:absolute;inset:40px;border:12px solid ${fg};border-radius:46px;display:flex;flex-direction:column;justify-content:center;align-items:center}
  .r{display:inline-flex;gap:80px;align-items:baseline;justify-content:center;font-size:128px;line-height:1.2;font-weight:700;white-space:nowrap}.k{font-family:K;font-stretch:88%}.d{font-family:D;font-stretch:88%}
  .e{display:inline-block;font:900 ${verb ? 292 : en.length > 11 ? 330 : 372}px/.98 B;letter-spacing:-.005em;white-space:nowrap;margin-top:10px}.s{font:800 142px/1.05 B;letter-spacing:.02em}.v{font:900 212px/.92 B;margin-top:14px}.v+.e{margin-top:0}</style>
  <div class=in><div class=r><span class=k>${kn}</span><span class=d>${hi}</span></div>${verb ? `<div class=v>${verb}</div>` : ''}<div class=e>${en}</div><div class=s>${sub}</div></div>`);
  await p.evaluate(async () => { await document.fonts.ready; for (const [q, max] of [['.e', 1330], ['.r', 1300]]) { const e = document.querySelector(q), f = parseFloat(getComputedStyle(e).fontSize), w = e.getBoundingClientRect().width; if (w > max) { e.style.fontSize = f * max / w + 'px'; e.style.gap = 80 * max / w + 'px'; } } }); await p.waitForTimeout(300);
  await p.screenshot({ path: `${root}/3d/textures_own/board_${n}.png` });
}
await b.close(); console.log('boards ok');
