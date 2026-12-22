// node shot.mjs <file.html> <outprefix>  -> 1440x900 and 390x844 stills
import { chromium } from 'playwright'; import { pathToFileURL } from 'url'; import path from 'path';
const [f, out] = process.argv.slice(2), b = await chromium.launch({ channel: 'chrome', args: ['--allow-file-access-from-files'] });
for (const [w, h] of [[1440, 900], [1365, 630], [390, 844]]) {
  const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: w < 500 ? 2 : 1 }); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('requestfailed', r => errs.push('404 ' + r.url().split('/').pop()));
  await p.goto(pathToFileURL(path.resolve(f)).href); await p.waitForLoadState('networkidle'); await p.waitForTimeout(700);
  await p.screenshot({ path: `${out}-${w}.png` });
  const o = await p.evaluate(() => ({ overflowX: document.documentElement.scrollWidth - innerWidth, small: [...document.querySelectorAll('a,button')].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.height < 24; }).length }));
  console.log(w, JSON.stringify(o), errs.join(' | '));
}
await b.close();
