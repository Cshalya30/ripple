// Dumps the page's own answer for every slider position, to compare with the Python version in model_check.py
import { chromium } from 'playwright'; import { pathToFileURL } from 'url'; import fs from 'fs';
const b = await chromium.launch({ channel: 'chrome', args: ['--allow-file-access-from-files'] }), p = await b.newPage(); await p.goto(pathToFileURL(process.argv[2]).href);
fs.writeFileSync(process.argv[3], await p.evaluate(() => { const r = []; for (let a = 25000; a <= 300000; a += 5000) for (let n = 0; n <= 16; n++) { const o = outcome(a, n), wait = Math.max(...used(a, n, o.buy)); r.push([a, n, o.over, o.buy, wait]) } return JSON.stringify(r) })); await b.close();
