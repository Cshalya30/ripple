// Copies the app's own feature list into the website, so the "Everything" page cannot drift. node site/tools/features.mjs   (frontend/src/lib/features.test.ts fails if it was not run)
import fs from 'node:fs'
import { FEATURES } from '../../frontend/src/lib/features.ts'
import { words } from '../../frontend/src/lib/words.ts'
const out = FEATURES.map(({ g, items }) => ({ name: words.p[`g_${g}`][0], items: items.map((f) => ({ name: words.f[f.k][0], line: f.line, ...(f.built && { built: true }) })) }))
fs.writeFileSync(new URL('../web/src/data/features.json', import.meta.url), JSON.stringify(out, null, 1) + '\n')
console.log(out.reduce((n, g) => n + g.items.length, 0), 'features')
