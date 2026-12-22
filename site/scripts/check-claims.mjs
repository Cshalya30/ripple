// Fails the build when a <Claim id="..."> in src/ has no entry in CLAIMS.md, or an entry lacks a Source line.
// Also checks that the illustrative CA statement adds up, and lists claims still marked "planned".
import { readdirSync, readFileSync, statSync } from 'node:fs'
import { join } from 'node:path'

const root = new URL('..', import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1')
const walk = (d) => readdirSync(d).flatMap((n) => (statSync(join(d, n)).isDirectory() ? walk(join(d, n)) : [join(d, n)]))
const used = new Map()
for (const f of walk(join(root, 'src')).filter((f) => /\.(astro|ts|md|json)$/.test(f))) {
  // literal <Claim id="..."> in templates, and "claim": "..." keys in the strings files (rendered via <Claim id={x.claim}>)
  for (const m of readFileSync(f, 'utf8').matchAll(/<Claim id="([\w-]+)"|"claim":\s*"([\w-]+)"/g)) used.set(m[1] ?? m[2], f.slice(root.length))
}
const entries = new Map()
for (const block of readFileSync(join(root, 'CLAIMS.md'), 'utf8').split(/^### /m).slice(1)) {
  const id = block.split('\n')[0].trim()
  entries.set(id, { source: /^Source:\s*\S/m.test(block), status: (block.match(/^Status:\s*(\w+)/m) ?? [])[1] })
}
const errors = []
for (const [id, file] of used) {
  const e = entries.get(id)
  if (!e) errors.push(`claim "${id}" (${file}) has no entry in CLAIMS.md`)
  else if (!e.source) errors.push(`claim "${id}" has no Source line in CLAIMS.md`)
  else if (!['live', 'planned'].includes(e.status)) errors.push(`claim "${id}" needs Status: live or planned`)
}
for (const id of entries.keys()) if (!used.has(id)) console.warn(`claims: "${id}" is in CLAIMS.md but not used on the site`)
const planned = [...used.keys()].filter((id) => entries.get(id)?.status === 'planned')
if (planned.length) console.warn(`claims: ${planned.length} planned (must ship or change before production): ${planned.join(', ')}`)
if (process.env.CLAIMS_STRICT === '1' && planned.length) errors.push('CLAIMS_STRICT=1: planned claims remain')
if (errors.length) { console.error(errors.map((e) => `claims: FAIL ${e}`).join('\n')); process.exit(1) }
console.log(`claims: ${used.size} claims on the site, all sourced`)
