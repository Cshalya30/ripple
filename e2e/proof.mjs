// The whole promise, in a real browser: upload a Tally export, see the breach day, try the three answers, plan 12 months for the bank, draft the stock statement, download both.
// Then the same story is read off the website, and the two must agree. Nothing here knows the right figures except EXPECT, which is the brief's own list.
// Usage: python start.py (in another window), then: node proof.mjs <out folder>
// RIPPLE_URL (app, http://localhost:8000) and SITE_URL (website, http://localhost:8001) can point elsewhere. The app must run on the story date (start.py does).
import { launchBrowser } from './browser.mjs'
import { mkdirSync, statSync, writeFileSync } from 'node:fs'

const APP = process.env.RIPPLE_URL || 'http://localhost:8000', SITE = process.env.SITE_URL || 'http://localhost:8001'
const OUT = process.argv[2] || 'proof-out'; mkdirSync(OUT, { recursive: true })
const EXPECT = { over: '₹1,39,550', breach: '18 January', cash: '₹1,39,550', left: '₹5,450', holdTo: '20 January', order: 'SO-0112', slip: '2 days', month: 'May 2027', more: '₹9,90,000' }
// Today writes short dates (18 Jan) and sets the rupee sign apart from a large figure; the brief writes 18 January.
const has = (text, want) => { const t = text.replace(/₹ /g, '₹'); return t.includes(want) || t.includes(want.replace(' January', ' Jan')) }
const WIDTHS = [[360, 740], [390, 844], [1365, 768], [1440, 900]]
const results = []
const check = (width, name, ok, detail = '') => { results.push({ width, name, ok: !!ok, detail }); console.log(`${ok ? 'PASS' : 'FAIL'}  ${width}  ${name}${ok ? '' : ` :: ${detail}`}`) }
const flat = (s) => (s || '').replace(/[\u2060\u2011]/g, (c) => (c === '\u2011' ? '-' : '')).replace(/\s+/g, ' ').trim()
const sideways = (p) => p.evaluate(() => document.documentElement.scrollWidth - innerWidth)
const watch = (p, errors) => { p.on('pageerror', (e) => errors.push(e.message)); p.on('console', (m) => m.type() === 'error' && !/401/.test(m.text()) && errors.push(m.text())) }

const browser = await launchBrowser()

async function app(width, height) {
  const small = width < 700
  const ctx = await browser.newContext({ viewport: { width, height }, acceptDownloads: true, hasTouch: small, isMobile: small, reducedMotion: width === 390 ? 'reduce' : 'no-preference' })
  const p = await ctx.newPage(), errors = []; p.setDefaultTimeout(15000); watch(p, errors)
  const shot = (name) => p.screenshot({ path: `${OUT}/app-${name}-${width}.png`, fullPage: true })
  const is = (name, ok, detail) => check(width, `app: ${name}`, ok, detail)

  await p.goto(`${APP}/login`)
  await p.getByRole('button', { name: 'Try it with a sample Tally export' }).click()
  await p.waitForSelector('.tally'); await p.waitForTimeout(300)
  const before = await (await ctx.request.get(`${APP}/api/answers`)).json()
  is('before the upload the 18 January breach is not there', before.over?.date !== '2027-01-18', JSON.stringify(before.over))
  const inputs = p.locator('input[type=file]')
  for (const [i, f] of ['bills-receivable.xlsx', 'bills-payable.xml', 'stock-summary.xlsx'].entries()) {
    const body = await (await ctx.request.get(`${APP}/api/tally/samples/${f}`)).body()
    await inputs.nth(i).setInputFiles({ name: f, mimeType: 'application/octet-stream', buffer: body })
    await p.locator('.tally-file').nth(i).locator('.tally-read').waitFor()
  }
  const read = flat(await p.locator('.tally').innerText())
  is('three files read, nothing disagrees with the totals in the files', /Bills read: 9/.test(read) && !/The file says/.test(read), read.slice(0, 300))
  is('upload page does not scroll sideways', (await sideways(p)) <= 0); await shot('1-upload')
  await p.getByRole('button', { name: 'Save to Ripple' }).click(); await p.waitForSelector('.way-pick')

  await p.locator('.stage-top').waitFor(); const head = flat(await p.locator('.stage-top').innerText())
  is('says the day and the amount over', has(head, EXPECT.over) && has(head, EXPECT.breach), head)
  is('Today does not scroll sideways', (await sideways(p)) <= 0); await shot('2-today')
  const said = {}
  for (const way of ['chase', 'cash', 'hold']) {
    const button = p.locator(`.way-pick[data-way=${way}]`)
    if (width === 1440) { await button.focus(); await p.keyboard.press('Enter') } else await button.click()
    await p.locator(`.way-card[data-w=${way}]`).waitFor(); await p.waitForTimeout(500)
    said[way] = flat(await p.locator('.way-card').innerText()); await shot(`3-${way}`)
    is(`${way} is marked enough`, /\bEnough\b/.test(said[way]) && !/not enough/i.test(said[way].replace(/Overdue, but not enough on its own: Buyer D/, '')), said[way])
  }
  is('Cash names the exact amount and the day', has(said.cash, EXPECT.cash) && has(said.cash, EXPECT.breach), said.cash)
  is('Chase leaves the right amount', has(said.chase, EXPECT.left) && has(said.chase, '₹1,45,000'), said.chase)
  is('Hold moves the steel and names the order that slips', has(said.hold, EXPECT.holdTo) && said.hold.includes(EXPECT.order) && said.hold.includes(EXPECT.slip), said.hold)

  await p.goto(`${APP}/app/bank#statement`); await p.waitForSelector('.sheet, button:has-text("Draft")')
  const draft = p.getByRole('button', { name: 'Draft January 2027' }); if (await draft.count()) await draft.first().click()
  await p.waitForSelector('.sheet')
  const sheet = flat(await p.locator('.sheet').innerText())
  is('stock statement is a draft, with drawing power', /Draft/.test(sheet) && /Drawing power/i.test(sheet), sheet.slice(0, 200))
  is('statement does not scroll sideways', (await sideways(p)) <= 0); await shot('4-statement')
  for (const kind of ['Excel', 'PDF']) {
    const [d] = await Promise.all([p.waitForEvent('download'), p.getByRole('link', { name: `Download ${kind}` }).click()])
    const to = `${OUT}/${width}-${d.suggestedFilename()}`; await d.saveAs(to)
    is(`${kind} downloads`, statSync(to).size > 2000, `${statSync(to).size} bytes`)
  }
  is('no errors in the browser', errors.length === 0, errors.slice(0, 3).join(' | '))
  await ctx.close()
}

async function site(width, height) {
  const small = width < 700
  const ctx = await browser.newContext({ viewport: { width, height }, hasTouch: small, isMobile: small, deviceScaleFactor: small ? 2 : 1, reducedMotion: 'reduce' })
  const p = await ctx.newPage(), errors = []; p.setDefaultTimeout(15000); watch(p, errors)
  const is = (name, ok, detail) => check(width, `site: ${name}`, ok, detail)
  await p.goto(SITE); await p.waitForTimeout(600)
  is('does not scroll sideways', (await sideways(p)) <= 0)
  await p.screenshot({ path: `${OUT}/site-1-top-${width}.png` })
  await p.locator('#show').click()
  const told = flat(await p.textContent('#how .s2'))
  is('How it works gives the same breach and slip', told.includes(EXPECT.over) && told.includes(EXPECT.order) && told.includes(EXPECT.slip), told)
  await p.locator('#how').screenshot({ path: `${OUT}/site-2-how-${width}.png` })
  const lead = flat(await p.textContent('#lead'))
  is('the message gives the same day and amount', lead.includes(EXPECT.over) && lead.includes(EXPECT.breach), lead)
  const pad = {}
  for (const way of ['cash', 'chase', 'hold']) { await p.locator(`.ans[data-a=${way}]`).click(); pad[way] = flat(`${await p.textContent(`.ans[data-a=${way}]`)} ${await p.textContent('#pt')} ${await p.textContent('#ps')}`) }
  is('Cash, Chase and Hold agree with the app', pad.cash.includes(EXPECT.cash) && pad.chase.includes(EXPECT.left) && pad.hold.includes(EXPECT.holdTo) && pad.hold.includes(EXPECT.order), JSON.stringify(pad))
  await p.locator('#message').screenshot({ path: `${OUT}/site-3-message-${width}.png` })
  const verdict = `${flat(await p.textContent('#verdict'))} ${flat(await p.textContent('#why'))}`; is('the 12 months say when the limit gets tight, and by how much', verdict.includes(EXPECT.month) && verdict.includes(EXPECT.more), verdict)
  await p.locator('#g_growth').fill('0'); await p.waitForTimeout(300); is('with no growth the 12 months stay inside the limit', !/more than your limit in/.test(flat(await p.textContent('#verdict'))), flat(await p.textContent('#verdict')))
  await p.locator('.fix select').selectOption({ label: 'Amount owed' }); is('naming the last column joins it', /4 of 4/.test(flat(await p.locator('#records').innerText())))
  for (const [n, id] of [['4-bank', 'bank'], ['4-records', 'records'], ['4-app', 'app'], ['5-facts', 'facts'], ['6-footer', 'pilot']]) await p.locator(`#${id}`).screenshot({ path: `${OUT}/site-${n}-${width}.png` })
  const text = await p.evaluate(() => document.body.innerText)
  is('no banned words or long dashes', !/Peenya|carton|kraft|flute|Munim|Tally integration|Yatra One|\u2014|\[MY /i.test(text))
  const joins = await p.evaluate(() => [...document.querySelectorAll('[data-join]')].filter((e) => e.offsetParent).map((e) => e.href))
  is('Join the pilot is hidden, or opens a WhatsApp chat', joins.every((h) => /^https:\/\/wa\.me\/\d{11,15}\?text=/.test(h)), joins.join(' '))
  const links = await p.evaluate(() => [...new Set([...document.querySelectorAll('a[href]')].map((a) => a.href.split('#')[0]).filter((h) => h.startsWith(location.origin)))])
  const apps = await p.evaluate(() => [...document.querySelectorAll('a')].filter((a) => /^Open the/.test(a.textContent.trim())).map((a) => a.href))
  is('the links to the app are there', apps.length > 1 && apps.every((h) => /^https?:/.test(h)), apps.join(' '))
  for (const h of links) { const r = await ctx.request.get(h); is(`${h.replace(SITE, '') || '/'} opens`, r.ok(), `${r.status()}`) }
  const lost = await p.evaluate(() => [...document.querySelectorAll('a[href*="#"]')].map((a) => a.getAttribute('href')).filter((h) => /^\/?#/.test(h) && !document.getElementById(h.split('#')[1])))
  is('every link inside the page has a place to go', lost.length === 0, lost.join(' '))
  is('no errors in the browser', errors.length === 0, errors.slice(0, 3).join(' | '))
  await p.goto(`${SITE}/everything`); await p.waitForTimeout(400); is('the Everything page fits', (await sideways(p)) <= 0); await p.screenshot({ path: `${OUT}/site-7-everything-${width}.png`, fullPage: true })
  await ctx.close()
}

for (const run of [app, site]) await Promise.all(WIDTHS.map(([w, h]) => run(w, h).catch((e) => check(w, `${run.name}: finished`, false, e.message.split('\n')[0]))))
await browser.close()
const failed = results.filter((r) => !r.ok).length
writeFileSync(`${OUT}/results.json`, JSON.stringify(results, null, 1))
console.log(`${results.length - failed} passed, ${failed} failed`)
process.exit(failed ? 1 : 0)
