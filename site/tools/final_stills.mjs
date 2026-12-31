// Photographs every page, screen and state of the finished build, for the hand-off and for reviewers.
// node final_stills.mjs <address of the finished build> <folder> [only]      Then: python final_stills.py <folder>
import { chromium } from 'playwright-core'
import fs from 'node:fs'
const [URL0, OUT, ONLY = ''] = process.argv.slice(2), raw = `${OUT}/raw`; fs.mkdirSync(raw, { recursive: true })
const b = await chromium.launch({ channel: 'chrome' }), SIZES = { laptop: [1440, 900], projector: [1366, 768], phone: [390, 844] }
const jobs = [], job = (name, f) => { if (name.startsWith(ONLY)) jobs.push([name, f]) }
const keep = {}, signIn = async (sample) => keep[sample] ??= (async () => { const c = await b.newContext(), r = await c.request.post(`${URL0}/api/auth/demo?sample=${sample}`, { headers: { 'X-Ripple': '1' } }); if (!r.ok()) throw new Error(`${sample} ${r.status()}`); const s = await c.storageState(); await c.close(); return s })()
const open = async (size, sample, more = {}) => { const [width, height] = SIZES[size]; const c = await b.newContext({ viewport: { width, height }, storageState: sample ? await signIn(sample) : undefined, isMobile: size === 'phone', hasTouch: size === 'phone', ...more }); const p = await c.newPage(); p.setDefaultTimeout(40000); p.on('pageerror', (e) => console.log('ERROR', e.message.slice(0, 200))); return p }
const ready = async (p) => { await p.waitForFunction(() => document.querySelector('main') && !document.querySelector('.skel, .stage.loading') && !/being recalculated|Working it out/.test(document.body.innerText), null, { timeout: 45000 }).catch(() => console.log('slow', p.url())); await p.waitForTimeout(1200) }
const shot = (p, name, o = {}) => p.screenshot({ path: `${raw}/${name}.jpg`, type: 'jpeg', quality: 90, ...o })

// ---- the app
const APP = { today: 'today', khata: 'khata', orders: 'orders', inventory: 'inventory', bank: 'bank', 'bank-ask': 'bank#ask', import: 'import', book: 'book', engine: 'engine', ask: 'ask', everything: 'everything', settings: 'settings' }
for (const [size, names] of Object.entries({ laptop: Object.keys(APP), projector: ['today', 'khata', 'bank', 'bank-ask'], phone: Object.keys(APP).filter((n) => n !== 'engine' && n !== 'settings') })) for (const n of names) job(`app-${size}-${n}`, async (name) => {
  const p = await open(size, 'factory'); await p.goto(`${URL0}/app/${APP[n]}`); await ready(p); await shot(p, name)
  if (size === 'phone') { await p.evaluate(() => scrollBy(0, innerHeight - 120)); await p.waitForTimeout(500); await shot(p, `${name}_2`); await p.evaluate(() => scrollBy(0, innerHeight - 120)); await p.waitForTimeout(500); await shot(p, `${name}_3`) }
  else if (size === 'laptop' && n !== 'today' && n !== 'ask') { const more = await p.evaluate(() => document.documentElement.scrollHeight - innerHeight); if (more > 200) { await p.evaluate(() => scrollBy(0, innerHeight - 90)); await p.waitForTimeout(500); await shot(p, `${name}_2`) } }
})
for (const n of ['today', 'khata', 'bank', 'book']) job(`app-laptop-empty-${n}`, async (name) => { const p = await open('laptop', 'factory-empty'); await p.goto(`${URL0}/app/${APP[n]}`); await ready(p); await shot(p, name) })
for (const size of ['laptop', 'phone']) job(`app-${size}-login`, async (name) => { const p = await open(size); await p.goto(`${URL0}/login`); await p.waitForTimeout(1500); await shot(p, name) })
const state = (n, route, act) => job(`app-laptop-state-${n}`, async (name) => { const p = await open('laptop', 'factory'); await p.goto(`${URL0}/app/${route}`); await ready(p); await act(p); await p.waitForTimeout(1200); await shot(p, name) })
state('cash', 'today', (p) => p.getByRole('button', { name: 'Cash', exact: true }).click())
state('hold', 'today', (p) => p.getByRole('button', { name: 'Hold', exact: true }).click())
state('msg', 'today', (p) => p.getByRole('button', { name: 'Write the message' }).click())
state('palette', 'today', (p) => p.keyboard.press('Control+k'))
state('pay', 'khata', (p) => p.getByRole('button', { name: 'Record payment' }).click())
state('drawer', 'khata', (p) => p.getByText('Buyer A', { exact: true }).first().click())
job('app-laptop-state-loading', async (name) => { const p = await open('laptop', 'factory'); await p.route('**/api/**', async (r) => { if (/me$/.test(r.request().url())) return r.continue(); await new Promise((d) => setTimeout(d, 12000)); r.continue().catch(() => {}) }); await p.goto(`${URL0}/app/khata`, { waitUntil: 'domcontentloaded' }); await p.waitForTimeout(2500); await shot(p, name) })

// ---- the website
for (const [size, stops] of Object.entries({ laptop: [0, .12, .27, .4, .47, .62, .8, .97], phone: [0, .27, .46, .6, .82, .97] })) job(`site-${size}-1-flight`, async (name) => {
  const p = await open(size); await p.goto(URL0); await p.waitForTimeout(6000)
  const far = await p.evaluate(() => document.querySelector('#take').offsetHeight - innerHeight)
  for (const [i, m] of stops.entries()) { await p.evaluate((y) => scrollTo(0, y), far * m); await p.waitForTimeout(2600); await shot(p, `${name}-${i}`) }
})
for (const size of ['laptop', 'phone']) for (const [n, path] of [['home', '/'], ['everything', '/everything']]) job(`site-${size}-2-${n}`, async (name) => {
  const p = await open(size, null, { reducedMotion: 'reduce' }); await p.goto(URL0 + path); await p.waitForTimeout(1500)
  const tall = await p.evaluate(() => document.documentElement.scrollHeight); for (let y = 0; y < tall; y += 600) { await p.evaluate((q) => scrollTo(0, q), y); await p.waitForTimeout(260) }
  await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(500); await shot(p, name, { fullPage: true })
})
const after = (n, sel, act) => ['laptop', 'phone'].forEach((size) => job(`site-${size}-3-after-${n}`, async (name) => { const p = await open(size, null, { reducedMotion: 'reduce' }); await p.goto(URL0); await p.waitForTimeout(1500); await p.locator(sel).scrollIntoViewIfNeeded(); await p.waitForTimeout(600); await act(p); await p.waitForTimeout(2600); await p.evaluate((q) => document.querySelector(q).scrollIntoView({ block: 'center' }), sel); await p.waitForTimeout(500); await shot(p, name) }))
after('guess', '#how .sheet', async (p) => { await p.focus('#dot'); for (let i = 0; i < 2; i++) await p.keyboard.press('PageUp'); await p.getByRole('button', { name: 'Show me' }).click() })
after('hindi', '#message', (p) => p.getByRole('button', { name: 'हिन्दी' }).click())
after('rec', '#records', (p) => p.selectOption('#bal', 'owed'))
after('tap', '#message', (p) => p.locator('.ans[data-a=hold]').click())
after('bank', '#bank .sheet', async (p) => { await p.locator('#bank input[type=range]').first().focus(); for (let i = 0; i < 10; i++) await p.keyboard.press('ArrowLeft') })
job('site-laptop-3-after-404', async (name) => { const p = await open('laptop'); await p.goto(`${URL0}/nothing-here`); await p.waitForTimeout(1200); await shot(p, name) })

await Promise.all(['factory', 'factory-empty'].map(signIn))
await Promise.all([0, 1, 2, 3].map(async () => { for (let j = jobs.shift(); j; j = jobs.shift()) await j[1](j[0]).catch((e) => console.log('MISSED', j[0], String(e).split('\n')[0])) }))
await b.close()
