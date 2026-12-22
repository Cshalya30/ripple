// Opens each of the three answers in the app and takes a picture. node ways_check.mjs <base> <out>
import { chromium } from 'playwright-core'
import { mkdirSync } from 'node:fs'
const [base, out] = process.argv.slice(2); mkdirSync(out, { recursive: true })
const b = await chromium.launch({ channel: 'chrome' })
await Promise.all([390, 1365].map(async (width) => {
  const ctx = await b.newContext({ viewport: { width, height: 1000 }, deviceScaleFactor: width < 700 ? 2 : 1 })
  await ctx.request.post(`${base}/api/auth/demo?sample=factory`, { headers: { 'X-Ripple': '1' } })
  const p = await ctx.newPage(); p.on('pageerror', (e) => console.log(width, e.message))
  await p.goto(`${base}/app/today`); await p.waitForSelector('.way-pick')
  console.log(width, await p.textContent('.answer'))
  for (const i of [0, 1, 2]) {
    await p.locator('.way-pick').nth(i).click(); await p.waitForTimeout(200)
    console.log(width, (await p.locator('.way').nth(i).innerText()).replace(/\n+/g, ' | '))
    await p.screenshot({ path: `${out}/way${i}-${width}.png` })
  }
}))
await b.close()
