// The first half of the full path: sample sign-in, three Tally files, preview, save, breach day. Also a messy file. node tally_check.mjs <base> <out>
import { chromium } from 'playwright-core'
import { mkdirSync } from 'node:fs'
const [base, out] = process.argv.slice(2); mkdirSync(out, { recursive: true })
const b = await chromium.launch({ channel: 'chrome' })
const messy = `<ENVELOPE>${[['A-1', 'Sharma Tools', '-12500.00', '1-Dec-26', '31-Dec-26'], ['A-2', 'Sharma Tools', '', '2-Dec-26', ''], ['A-3', '', '-90.00', '2-Dec-26', ''], ['A-4', 'Rao Metals', '700.00', '3-Dec-26', ''], ['A-5', 'Rao Metals', 'abc', '3-Dec-26', '']]
  .map(([r, p, a, d, u]) => `<BILLFIXED><BILLDATE>${d}</BILLDATE><BILLREF>${r}</BILLREF><BILLPARTY>${p}</BILLPARTY></BILLFIXED><BILLCL>${a}</BILLCL><BILLDUE>${u}</BILLDUE>`).join('')}</ENVELOPE>`
await Promise.all([390, 1365].map(async (width) => {
  const ctx = await b.newContext({ viewport: { width, height: 900 } })
  const p = await ctx.newPage(); p.setDefaultTimeout(8000); p.on('pageerror', (e) => console.log(width, 'ERROR', e.message)); p.on('console', (m) => m.type() === 'error' && !/401/.test(m.text()) && console.log(width, 'console', m.text()))
  await p.goto(`${base}/login`)
  await p.screenshot({ path: `${out}/login-${width}.png` })
  await p.getByRole('button', { name: /sample Tally export/ }).click()
  await p.waitForSelector('.tally')
  const files = {}
  for (const f of ['bills-receivable.xlsx', 'bills-payable.xml', 'stock-summary.xlsx']) files[f] = { name: f, mimeType: 'application/octet-stream', buffer: await (await ctx.request.get(`${base}/api/tally/samples/${f}`)).body() }
  const inputs = p.locator('input[type=file]')
  await inputs.nth(0).setInputFiles({ name: 'ಬಿಲ್.xml', mimeType: 'text/xml', buffer: Buffer.from(messy) })
  await p.waitForSelector('.left-out')
  await p.screenshot({ path: `${out}/messy-${width}.png`, fullPage: true })
  await inputs.nth(1).setInputFiles(files['stock-summary.xlsx']); await p.waitForSelector('[role=alert], .error-note')
  console.log(width, 'wrong file:', (await p.locator('.tally-file').nth(1).innerText()).split('\n').slice(-1)[0])
  let i = 0; for (const f of Object.values(files)) { await inputs.nth(i++).setInputFiles(f); await p.waitForTimeout(700) }
  await p.screenshot({ path: `${out}/read-${width}.png`, fullPage: true })
  console.log(width, 'sideways', await p.evaluate(() => document.documentElement.scrollWidth - innerWidth))
  await p.getByRole('button', { name: 'Save to Ripple' }).click()
  await p.waitForSelector('.way-pick')
  const write = p.getByRole('button', { name: "Write today's message now" }); if (await write.count()) await write.click()
  await p.waitForSelector('.bubble')
  for (const [l, n] of [['en', 'English'], ['kn', 'ಕನ್ನಡ'], ['hi', 'हिन्दी']]) {
    await p.getByRole('button', { name: n, exact: true }).click(); await p.locator('.bubble').scrollIntoViewIfNeeded()
    await p.screenshot({ path: `${out}/morning-${l}-${width}.png` })
    console.log(width, l, (await p.locator('.bubble').innerText()).replace(/\n+/g, ' / '))
  }
  console.log(width, 'link', (await p.getByRole('link', { name: 'Open in WhatsApp' }).getAttribute('href')).slice(0, 60))
  await p.goto(`${base}/app/settings`); await p.getByText('Morning message').scrollIntoViewIfNeeded(); await p.screenshot({ path: `${out}/morning-settings-${width}.png` })
  await p.goto(`${base}/app/today`); await p.waitForSelector('.way-pick')
  console.log(width, await p.textContent('.answer'), '|', (await p.locator('.way-line').allTextContents()).join(' | '))
}))
await b.close()
