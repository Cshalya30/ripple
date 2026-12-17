// Reports Kannada progress. /kn/ is not generated while any TODO_NATIVE remains (src/lib/i18n.ts), so a half-written
// or machine-translated page can never be published. KN_REQUIRED=1 turns a remaining TODO into a build failure.
import { readFileSync } from 'node:fs'
const kn = JSON.parse(readFileSync(new URL('../src/i18n/kn.json', import.meta.url), 'utf8'))
const count = (v) => typeof v === 'string' ? +v.includes('TODO_NATIVE') : Array.isArray(v) ? v.reduce((n, x) => n + count(x), 0)
  : v && typeof v === 'object' ? Object.entries(v).reduce((n, [k, x]) => (k.startsWith('_') ? n : n + count(x)), 0) : 0
const todo = count(kn)
if (todo && process.env.KN_REQUIRED === '1') { console.error(`kn: FAIL ${todo} strings still TODO_NATIVE`); process.exit(1) }
console.log(todo ? `kn: ${todo} strings await a native writer; /kn/ is not published` : 'kn: complete; /kn/ is published')
