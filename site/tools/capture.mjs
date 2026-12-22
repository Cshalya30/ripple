// node capture.mjs <outdir> name=url ...   -> first screen + mid-page at 1440 and 390, plus type/colour facts
import { chromium } from 'playwright'; import fs from 'fs';
const [out, ...sites] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const b = await chromium.launch({ channel: 'chrome' }); const facts = {};
await Promise.all(sites.map(async s => {
  const i = s.indexOf('='), name = s.slice(0, i), url = s.slice(i + 1);
  for (const [w, h] of [[1440, 900], [390, 844]]) {
    const p = await b.newPage({ viewport: { width: w, height: h } });
    try {
      const r = await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 45000 }); await p.waitForTimeout(5000);
      await p.screenshot({ path: `${out}/${name}-${w}-top.png` });
      if (w === 1440) {
        facts[name] = await p.evaluate(() => { const c = e => e && getComputedStyle(e), h = c(document.querySelector('h1')), y = c(document.body);
          return { title: document.title, h1: document.querySelector('h1')?.innerText?.slice(0, 120), h1Font: h?.fontFamily?.slice(0, 80), h1Size: h?.fontSize, h1Weight: h?.fontWeight, h1Track: h?.letterSpacing, body: y.fontFamily.slice(0, 80), bg: y.backgroundColor, color: y.color, height: document.documentElement.scrollHeight }; });
        facts[name].status = r?.status();
        for (const n of [1, 2]) { await p.mouse.move(700, 450); for (let k = 0; k < 6; k++) { await p.mouse.wheel(0, 350); await p.waitForTimeout(180); } await p.waitForTimeout(1200); await p.screenshot({ path: `${out}/${name}-${w}-s${n}.png` }); }
      }
    } catch (e) { facts[name + w] = 'FAILED ' + e.message.split('\n')[0]; }
    await p.close();
  }
}));
await b.close(); fs.writeFileSync(`${out}/facts.json`, JSON.stringify(facts, null, 1)); console.log(JSON.stringify(facts, null, 1));
