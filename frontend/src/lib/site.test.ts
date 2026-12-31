import { describe, expect, it } from 'vitest'
import check from '../../../tests/site_year.json'
import shown from '../../../site/web/src/data/features.json'
import { HABIT, year } from '../../../site/web/src/lib/model'
import { FEATURES } from './features'
import { words } from './words'

// The website must not drift from the app. If one of these fails, run node site/tools/features.mjs or node site/tools/year_check.mjs and look at what changed.
describe('the website says what the app does', () => {
  it('lists the same features, with the same ones still being built', () => {
    expect(shown).toEqual(FEATURES.map(({ g, items }) => ({ name: words.p[`g_${g}` as keyof typeof words.p][0], items: items.map((f) => ({ name: words.f[f.k as keyof typeof words.f][0], line: f.line, ...(f.built && { built: true }) })) })))
  })
  it('gives the 12 months that tests/test_sample_factory.py holds against the server', () => {
    expect(check.habit).toEqual(HABIT)
    for (const [g, months] of check.plans as [number[], number[]][]) expect(year({ growth: g[0], buyers: g[1], stock: g[2] }).months.map((m) => m.bank)).toEqual(months)
  })
})
