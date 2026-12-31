// The app pictures on the website, from the running app with the sample factory.
//   node app_shots_v.mjs <app address> <folder for pngs>   then: python app_shots_v.py <folder> <site/web/public/img/app>
import { chromium } from 'playwright-core'
import { mkdirSync } from 'node:fs'
const [base, out] = process.argv.slice(2); mkdirSync(out, { recursive: true })
const b = await chromium.launch({ channel: 'chrome' }), first = await b.newContext()
const login = await first.request.post(`${base}/api/auth/demo?sample=factory`, { headers: { 'X-Ripple': '1' } }); if (!login.ok()) throw Error(`sign in: ${login.status()}`)
const state = await first.storageState()
/** name, page, window, sharpness, and the part to cut out (nothing = the whole window) */
const SHOTS = [
  ['today', 'today', 1440, 900, 1.53], ['phone', 'today', 390, 800, 2], ['chase', 'today', 1440, 900, 2.5, '.way-card'],
  // one phone screen for each group on the Everything page, from the piece named here downwards
  ['g-ahead', 'book', 390, 540, 2.2, '', '.leaf'], ['g-act', 'today', 390, 540, 2.2, '', '.way-card'], ['g-records', 'khata', 390, 540, 2.2, '', '.leaf'], ['g-bank', 'bank#ask', 390, 540, 2.2, '', '.ask-bank-body'], ['g-ask', 'ask', 390, 540, 2.2, '', '.leaf'],
]
await Promise.all(SHOTS.filter((s) => !process.env.ONLY || s[0].startsWith(process.env.ONLY)).map(async ([name, page, w, h, scale, part, from]) => {
  const c = await b.newContext({ storageState: state, viewport: { width: w, height: h }, deviceScaleFactor: scale, isMobile: w < 700, hasTouch: w < 700, reducedMotion: 'reduce' }), p = await c.newPage()
  await p.route('**/*agentation*', (r) => r.abort()); await p.goto(`${base}/app/${page}`); await p.waitForSelector(page === 'today' ? '.stage:not(.loading)' : '.leaf', { timeout: 30000 }); await p.waitForFunction(() => !document.querySelector('.skel')); await p.waitForTimeout(2500)
  await p.addStyleTag({ content: '.cookie-notice{display:none!important}' })
  if (from) {
    if (page === 'ask') { await p.locator('.leaf button', { hasText: 'When does my limit break?' }).first().click(); await p.waitForTimeout(3500) }
    await p.addStyleTag({ content: '.dock,.topbar{display:none!important}' }); await p.evaluate((q) => { const e = document.querySelector(q); scrollTo(0, e.getBoundingClientRect().top + scrollY - (q === '.ask-bank-body' ? 24 : 0)) }, from); await p.waitForTimeout(600)
  }
  if (part) { const e = p.locator(part).first(); if (await e.count()) await e.screenshot({ path: `${out}/${name}.png` }); else console.log('not found', name, await p.evaluate(() => [...document.querySelectorAll('main section')].map((x) => x.id + '.' + x.className).join(' | '))) }
  else await p.screenshot({ path: `${out}/${name}.png` })
  await c.close()
}))
await b.close()
