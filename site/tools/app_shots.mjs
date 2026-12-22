// Pictures of the app. node app_shots.mjs <base> <out folder> <widths> <route,route>  (the server must be running)
import { chromium } from 'playwright-core'
import { mkdirSync } from 'node:fs'
const [base, out, widths = '390,1365', routes = 'today,bank', lang = 'en', full = '1'] = process.argv.slice(2)
mkdirSync(out, { recursive: true })
const browser = await chromium.launch({ channel: 'chrome' })
const first = await browser.newContext()
const login = await first.request.post(`${base}/api/auth/demo?sample=factory`, { headers: { 'X-Ripple': '1' } })
if (!login.ok()) throw new Error(`sign in: ${login.status()}`)
if (lang !== 'en') await first.request.put(`${base}/api/me/prefs`, { headers: { 'X-Ripple': '1' }, data: { language_ui: lang } })
const state = await first.storageState()
await Promise.all(widths.split(',').map(async (w) => {
  const width = +w, phone = width < 700
  const ctx = await browser.newContext({ storageState: state, viewport: { width, height: phone ? 844 : 900 }, deviceScaleFactor: phone ? 2 : 1, hasTouch: phone, isMobile: phone })
  const page = await ctx.newPage()
  page.on('pageerror', (e) => console.log(width, 'PAGE ERROR', e.message))
  page.on('console', (m) => m.type() === 'error' && console.log(width, 'console', m.text()))
  for (const route of routes.split(',')) {
    await page.goto(`${base}/app/${route}`)
    await page.waitForSelector('.page, .page-wide, .ask-page', { timeout: 15000 })
    await page.waitForFunction(() => !document.querySelector('.skel'), null, { timeout: 15000 }).catch(() => console.log(width, route, 'still loading'))
    await page.waitForTimeout(400)
    const wide = await page.evaluate(() => { const m = document.querySelector('.main'); return Math.max(document.documentElement.scrollWidth - innerWidth, m ? m.scrollWidth - m.clientWidth : 0) })
    if (wide > 1) console.log(width, route, 'scrolls sideways by', wide)
    if (full === '1') { // the page scrolls inside .main, so grow the window to its height
      const h = await page.evaluate(() => { const m = document.querySelector('.main'); return m ? m.scrollHeight + innerHeight - m.clientHeight : document.documentElement.scrollHeight })
      await page.setViewportSize({ width, height: Math.min(4200, Math.max(phone ? 844 : 900, h)) }); await page.waitForTimeout(250)
    }
    await page.screenshot({ path: `${out}/${route.replace(/\W+/g, '-')}-${width}${lang === 'en' ? '' : '-' + lang}.png` })
    await page.setViewportSize({ width, height: phone ? 844 : 900 })
  }
}))
await browser.close()
