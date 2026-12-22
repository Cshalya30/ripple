// node state.mjs <file.html> <outprefix> <selector> <i,j,..>  -> opens each item and shoots it at 1440 and 390, checks the open card stays on screen
import { chromium } from 'playwright'; import { pathToFileURL } from 'url'; import path from 'path';
const [f, out, sel, idx] = process.argv.slice(2), b = await chromium.launch({ channel: 'chrome', args: ['--allow-file-access-from-files'] });
await Promise.all([[1440, 900], [1365, 630], [390, 844]].map(async ([w, h]) => {
  const p = await b.newPage({ viewport: { width: w, height: h } }); await p.goto(pathToFileURL(path.resolve(f)).href); await p.waitForLoadState('networkidle');
  for (const i of idx.split(',')) {
    await p.locator(sel).nth(+i).evaluate(e => { e.scrollIntoView({ inline: 'center', block: 'nearest' }); e.click(); }); await p.waitForTimeout(650); await p.screenshot({ path: `${out}-${w}-open${i}.png` });
    const r = await p.evaluate(() => { const c = document.querySelector('.card.on,.brd.on span,.sign.on>span').getBoundingClientRect(); return [c.left, c.top, innerWidth - c.right, innerHeight - c.bottom].map(Math.round); });
    console.log(w, 'open', i, 'margins L T R B', r.join(' '), Math.min(...r) < 0 ? 'OFF SCREEN' : 'ok'); await p.keyboard.press('Escape'); await p.waitForTimeout(300);
  }
}));
await b.close();
