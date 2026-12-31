// Writes what the website's 12-month sum gives, so the server's sum can be held against it. node site/tools/year_check.mjs   (tests/test_sample_factory.py and frontend/src/lib/site.test.ts read the file)
import fs from 'node:fs'
import { HABIT, year } from '../web/src/lib/model.ts'
const plans = [[0, HABIT.buyers, HABIT.stock], [20, HABIT.buyers, HABIT.stock], [50, 60, 30], [-10, 120, 90], [35, 45, 49]].map((g) => [g, year({ growth: g[0], buyers: g[1], stock: g[2] }).months.map((m) => m.bank)])
fs.writeFileSync(new URL('../../tests/site_year.json', import.meta.url), JSON.stringify({ habit: HABIT, plans }) + '\n')
