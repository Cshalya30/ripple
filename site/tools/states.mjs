// The whole page in 17 states at three sizes: pictures and text, so two builds can be compared. node states.mjs <url> <outDir>
import { chromium } from 'playwright-core'
import fs from 'node:fs'
const [url, out] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true })
const b = await chromium.launch({ channel: 'chrome' })
await Promise.all([[1440, 900], [1365, 630], [390, 844]].map(async ([w, h]) => {
  const p = await b.newPage({ viewport: { width: w, height: h } }), errors = [], text = {}
  p.on('pageerror', e => errors.push(e.message)); p.on('console', m => m.type() === 'error' && errors.push(m.text())); p.on('requestfailed', r => errors.push('failed ' + r.url()))
  await p.goto(url, { waitUntil: 'networkidle' })
  for (const id of ['how', 'message', 'ca', 'facts', 'pilot', 'hero']) { await p.evaluate(i => document.getElementById(i).scrollIntoView({ behavior: 'instant' }), id); await p.waitForTimeout(250) }
  await p.waitForLoadState('networkidle'); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(600)
  const shot = async (sel, name) => {
    await p.mouse.move(0, 0); await p.waitForTimeout(700); await p.evaluate(() => document.activeElement?.blur())
    const q = `${out}/${w}-${name}.png`; if (sel) await p.locator(sel).screenshot({ path: q, animations: 'disabled' }); else await p.screenshot({ path: q, fullPage: true, animations: 'disabled' })
    text[name] = await p.evaluate(s => { const e = s ? document.querySelector(s) : document.body; return [e.innerText, ...[...e.querySelectorAll('[aria-label],[aria-valuetext],[aria-pressed],[aria-expanded],[aria-disabled]')].filter(x => x.checkVisibility()).map(x => ['aria-label', 'aria-valuetext', 'aria-valuenow', 'aria-pressed', 'aria-expanded', 'aria-disabled'].map(a => x.getAttribute(a)).join('|')), ...[...e.querySelectorAll('svg text')].map(t => t.textContent + ' ' + Math.round(t.getBoundingClientRect().x))].join('\n') }, sel) }
  await shot('', '01-page')
  for (let i = 0; i < 4; i++) { await p.locator('.sign').nth(i).click(); await shot('#hero', `0${i + 2}-sign${i + 1}`); await p.keyboard.press('Escape') }
  await p.click('#show'); await p.waitForTimeout(2200); await shot('#how', '06-told')
  await p.click('#own'); await shot('#how', '07-own')
  const set = (id, v) => p.evaluate(([id, v]) => { const e = document.getElementById(id); Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(e, v); e.dispatchEvent(new Event('input', { bubbles: true })); e.dispatchEvent(new Event('change', { bubbles: true })) }, [id, v])
  await set('amt', '100000'); await set('days', '2'); await shot('#how', '08-try-fits'); await set('amt', '300000'); await set('days', '16'); await shot('#how', '09-try-late')
  await p.click('#again'); await p.focus('#dot'); for (let i = 0; i < 5; i++) await p.keyboard.press('PageUp'); await shot('#how', '10-guess-over')
  for (const [i, a] of ['cash', 'chase', 'hold'].entries()) { await p.click(`.ans[data-a=${a}]`); await p.waitForTimeout(900); await shot('#message', `1${i + 1}-${a}`) }
  await p.click('.tongue [data-l=kn]'); await shot('#message', '14-kn'); await p.click('.tongue [data-l=hi]'); await shot('#message', '15-hi')
  for (let i = 0; i < 11; i++) await p.click('.num [data-k=debt][data-d="-1"]'); await shot('#ca', '16-over')
  for (let i = 0; i < 4; i++) await p.click('.num [data-k=age][data-d="1"]'); await shot('#ca', '17-old')
  text.links = await p.evaluate(() => [...document.querySelectorAll('a')].map(a => `${a.getAttribute('href')} ${a.hidden} ${a.textContent.trim()}`).join('\n')); text.title = await p.title(); text.headings = await p.evaluate(() => [...document.querySelectorAll('h1,h2,h3')].map(h => h.tagName + ' ' + h.textContent).join('\n'))
  fs.writeFileSync(`${out}/${w}.json`, JSON.stringify(text, null, 1)); console.log(w, 'errors:', errors.length, errors.slice(0, 5))
}))
await b.close()
