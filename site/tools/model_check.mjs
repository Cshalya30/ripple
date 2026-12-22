// Dumps the site's own answer for every slider position, to compare with the Python version in model_check.py. node model_check.mjs <out.json>
import fs from 'node:fs'
import { outcome, used } from '../web/src/lib/model.ts'
const r = []
for (let a = 25000; a <= 300000; a += 5000) for (let n = 0; n <= 16; n++) { const o = outcome(a, n); r.push([a, n, o.over, o.buy, Math.max(...used(a, n, o.buy))]) }
fs.writeFileSync(process.argv[2], JSON.stringify(r))
