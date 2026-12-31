// OLD: written for the yarn demo. It presses "Open demo business", which no longer exists, so it does not run. Use proof.mjs and audit-*.mjs.
import { launchBrowser } from './browser.mjs'

const BASE = process.env.RIPPLE_URL || 'http://localhost:8000'
const OUT = process.argv[2] || '.'
const only = process.argv[3]
const browser = await launchBrowser()
const errors = []

async function page(viewport = { width: 1440, height: 900 }) {
  const ctx = await browser.newContext({ viewport })
  ctx.setDefaultTimeout(15000) // a missed element fails its step quickly instead of stalling the run
  const p = await ctx.newPage()
  p.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') errors.push(`[${m.type()}] ${m.text().slice(0, 300)}`) })
  p.on('pageerror', (e) => errors.push(`[pageerror] ${e.message}`))
  p.on('response', (r) => { if (r.status() >= 400 && r.url().includes('/api/')) errors.push(`[http ${r.status()}] ${r.request().method()} ${r.url()}`) })
  return p
}

const shot = (p, name) => p.screenshot({ path: `${OUT}/${name}.png`, fullPage: false })
/** The screens that are not one of the five places are under More. */
const more = async (p, name) => { await p.getByRole('button', { name: 'More' }).click(); await p.getByRole('link', { name: new RegExp(`^${name}`) }).click() }
const step = async (name, fn) => { try { await fn() } catch (e) { errors.push(`[step ${name}] ${e.message.split('\n')[0]}`) } }

const p = await page()
await p.goto(`${BASE}/login`)
await shot(p, 'login')
await p.getByRole('button', { name: /Open demo business/ }).click()
await p.waitForURL('**/app/today')
await p.waitForSelector('text=Do today', { timeout: 15000 })
await p.waitForTimeout(800)
await shot(p, 'today')

if (!only || only === 'engine') {
  await step('engine', async () => {
    await more(p, 'Day by day')
    await p.waitForSelector('.pnode', { timeout: 15000 })
    await p.waitForTimeout(800)
    await shot(p, 'engine-network')
    await p.getByRole('tab', { name: 'flow' }).click()
    await p.waitForSelector('.enode', { timeout: 15000 })
    await p.waitForTimeout(800)
    await shot(p, 'engine-flow')
    await p.locator('.palette-item', { hasText: 'Supplier payments' }).click()
    await p.locator('.palette-item', { hasText: 'Pay Sharma Yarn Mills' }).first().click()
    await p.waitForTimeout(800)
    await shot(p, 'engine-flow-selected')
    await p.getByRole('tab', { name: 'decisions' }).click()
    await p.waitForTimeout(1000)
    await shot(p, 'engine-decisions')
  })
}
await step('book', async () => {
  await more(p, 'The next 90 days')
  await p.waitForSelector('text=Ways to fix it', { timeout: 15000 })
  await p.waitForTimeout(6000)
  await shot(p, 'book-position')
  await p.locator('#fixes').scrollIntoViewIfNeeded()
  await p.waitForTimeout(500)
  await shot(p, 'book-fixes')
})
await step('risk', async () => {
  await p.getByRole('tab', { name: 'Risk & Finance' }).click()
  await p.waitForSelector('.guard-hero', { timeout: 15000 })
  await p.waitForTimeout(8000) // the Monte Carlo risk job runs in the background
  await shot(p, 'risk-finance')
  await p.getByRole('tab', { name: 'Position' }).click()
  await p.waitForSelector('text=Ways to fix it', { timeout: 15000 })
})
await step('scenario', async () => {
  await p.locator('tr', { hasText: 'Pay Sharma Yarn Mills in two parts' }).getByRole('button', { name: 'Try in engine' }).click()
  await p.waitForURL('**/app/engine')
  await p.waitForSelector('.enode', { timeout: 15000 })
  await p.waitForTimeout(2000)
  await shot(p, 'scenario-comparison')
})
await step('khata', async () => {
  await p.getByRole('link', { name: 'Collect and Pay' }).click()
  await p.waitForSelector('text=Kaveri Boutique', { timeout: 15000 })
  await shot(p, 'khata')
  await p.locator('tr', { hasText: 'Kaveri Boutique' }).first().click()
  await p.waitForSelector('.drawer', { timeout: 10000 })
  await p.waitForTimeout(600)
  await shot(p, 'party-drawer')
  await p.locator('.drawer').getByRole('button', { name: 'Remind' }).first().click()
  await p.waitForSelector('text=Open in WhatsApp', { timeout: 10000 })
  await p.getByRole('button', { name: 'தமிழ்' }).click()
  await p.waitForTimeout(800)
  await shot(p, 'reminder-composer-tamil')
  // Close both explicitly: the composer sits on top of the party drawer.
  await p.locator('.dialog').getByRole('button', { name: 'Close' }).click()
  await p.waitForSelector('.dialog', { state: 'detached' })
  await p.locator('.drawer').getByRole('button', { name: 'Close' }).click()
  await p.waitForSelector('.drawer', { state: 'detached' })
})
await step('ask', async () => {
  await p.getByRole('link', { name: 'Ask Ripple' }).click()
  await p.getByRole('textbox', { name: 'Ask Ripple' }).fill('Why is there a dip?')
  await p.keyboard.press('Enter')
  await p.waitForSelector('text=From your records', { timeout: 20000 })
  await shot(p, 'ask')
})
await step('orders', async () => {
  await p.getByRole('link', { name: 'Orders and Stock' }).click()
  await p.waitForSelector('text=SO-0109', { timeout: 15000 })
  await shot(p, 'orders')
  await p.getByRole('link', { name: 'New order?' }).click()
  await p.waitForTimeout(500)
  await shot(p, 'order-check')
})
await step('inventory', async () => {
  await p.getByRole('link', { name: 'Stock', exact: true }).click()
  await p.waitForSelector('text=RM-YRN-C40', { timeout: 15000 })
  await shot(p, 'inventory')
})
await step('settings', async () => {
  await more(p, 'Settings')
  await p.waitForSelector('text=Money rules', { timeout: 15000 })
  await shot(p, 'settings')
})
await step('payment', async () => {
  await p.getByRole('link', { name: 'Today' }).click()
  await p.waitForSelector('text=Do today')
  await p.locator('li', { hasText: 'Kaveri' }).getByRole('button').first().click()
  await p.keyboard.press('Escape')
  await p.keyboard.press('/')
  await p.waitForTimeout(300)
  await p.keyboard.type('pay kaveri')
  await p.waitForTimeout(500)
  await shot(p, 'command-palette')
  await p.keyboard.press('Enter')
  await p.waitForSelector('text=Save and recalculate', { timeout: 10000 })
  await p.waitForTimeout(1200)
  await shot(p, 'payment-dialog')
  await p.getByRole('button', { name: 'Save and recalculate' }).click()
  await p.waitForTimeout(2500)
  await shot(p, 'after-payment')
})

const m = await page({ width: 390, height: 844 })
await step('mobile', async () => {
  await m.goto(`${BASE}/login`)
  await m.getByRole('button', { name: /Open demo business/ }).click()
  await m.waitForSelector('text=Do today', { timeout: 15000 })
  await m.evaluate(() => fetch('/api/me/prefs', { method: 'PUT', headers: { 'Content-Type': 'application/json', 'X-Ripple': '1' }, body: JSON.stringify({ language_ui: 'ta' }) }))
  await m.reload()
  await m.waitForTimeout(2000)
  await shot(m, 'mobile-today-tamil')
  const overflow = await m.evaluate(() => document.querySelector('.main').scrollWidth - document.querySelector('.main').clientWidth)
  errors.push(`[info] mobile horizontal overflow px: ${overflow}`)
})

console.log(errors.join('\n') || 'no errors')
await browser.close()
