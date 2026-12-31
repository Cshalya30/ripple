// The pinned labels over the roof-off still, in the site's own pin style. Every figure comes from the site's model (site/web/src/lib/model.ts).
// node label.mjs <graded.webp> <pins.json> <out.png> <css width> <css height> [phone]
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url'; import { createRequire } from 'node:module'
const here = path.dirname(fileURLToPath(import.meta.url)), web = path.join(here, '../../web'), [img, pinsAt, out, W, H, phone] = process.argv.slice(2)
const m = await import(pathToFileURL(path.join(web, 'src/lib/model.ts'))), pins = JSON.parse(fs.readFileSync(pinsAt)), short = (d) => `${m.weekday(d).slice(0, 3)} ${d} Jan`
const L = [
  { k: 'steel', t: 'Round bar not paid for', big: m.inr(m.LOT), sub: `due ${short(m.BUY)}` },
  { k: 'machine', t: 'Machine waiting', big: '', sub: `for Order ${m.ORDER}` },
  { k: 'order', t: `Order ${m.ORDER}`, big: `${m.GAP.slip} days late`, sub: `if the steel comes ${short(m.GAP.buy)}`, bad: true },
]
const dx = phone ? { steel: -64, machine: -58, order: -40 } : {}, css = fs.readFileSync(path.join(web, 'src/styles/site.css'), 'utf8').replaceAll('/fonts/', pathToFileURL(path.join(web, 'public/fonts')).href + '/')
const html = `<!doctype html><meta charset=utf8><style>${css}
html,body{margin:0;background:#06170F;overflow:hidden}.still{position:relative;width:${W}px;height:${H}px;overflow:hidden;font-family:"Ripple Sans";color:var(--on)}.still>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.pin{opacity:1!important}.pin small{display:block!important}.pin b{display:block!important}.pin b:empty{display:none!important}.pin>div{padding:${phone ? '8px 13px 9px' : '10px 15px 11px'}!important;border-radius:16px!important;background:linear-gradient(160deg,#16382A,#071C13)}.pin.bad>div{background:linear-gradient(160deg,#A82A16,#6A1408)}.pin.bad :is(span,small){color:#FFE3DA!important}.pin.bad i{background:#FF7A5C!important}.pin[data-k=machine] i{background:var(--mari)}
.pin span{color:var(--on)!important;font-size:${phone ? 14 : 15}px!important}.pin b{font-size:${phone ? 21 : 25}px!important}.pin small{font-size:${14}px!important}.pin::before{background:#0B2E22!important;box-shadow:0 0 0 1px rgba(246,239,223,.55);height:${phone ? 24 : 44}px!important}.pin>div{bottom:${phone ? 30 : 50}px!important}
${phone ? '.pin[data-k=order]::before{height:58px!important}.pin[data-k=order]>div{bottom:64px!important}.pin[data-k=machine]::before{height:12px!important}.pin[data-k=machine]>div{bottom:17px!important}' : '.pin[data-k=order]::before{height:84px!important}.pin[data-k=order]>div{bottom:90px!important}'}
.fine2{position:absolute;left:${phone ? 16 : 28}px;bottom:${phone ? 14 : 20}px;margin:0;font-size:14px;padding:6px 12px;border-radius:9px;background:rgba(6,23,15,.82);color:var(--on)}</style>
<div class=still><img src="${pathToFileURL(path.resolve(img)).href}">${L.map((p) => `<div class="pin${p.bad ? ' bad' : ''}" data-full data-k="${p.k}" style="left:${pins[p.k][0] * 100}%;top:${pins[p.k][1] * 100}%;--dx:${dx[p.k] || 0}px"><i></i><div><span>${p.t}</span><b>${p.big}</b><small>${p.sub}</small></div></div>`).join('')}<p class=fine2>Sample figures. An illustration, not a real factory.</p></div>`
const page_ = out.replace(/\.png$/, '.html'); fs.writeFileSync(page_, html)
const { chromium } = createRequire(path.join(here, '../../tools/x.mjs'))('playwright'), b = await chromium.launch({ channel: 'chrome', args: ['--allow-file-access-from-files'] }), p = await b.newPage({ viewport: { width: +W, height: +H }, deviceScaleFactor: phone ? 3 : 2 })
await p.goto(pathToFileURL(page_).href); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300)
const clash = await p.evaluate(() => { const r = [...document.querySelectorAll('.pin>div,.fine2')].map((e) => e.getBoundingClientRect()), o = []; r.forEach((a, i) => { if (a.left < 8 || a.top < 8 || a.right > innerWidth - 8 || a.bottom > innerHeight - 8) o.push('off ' + i); r.slice(i + 1).forEach((c, j) => { if (a.left < c.right && c.left < a.right && a.top < c.bottom && c.top < a.bottom) o.push(`clash ${i}/${i + 1 + j}`) }) }); return [o, document.fonts.check('16px "Ripple Sans"')] })
await p.screenshot({ path: out }); await b.close(); fs.unlinkSync(page_); console.log(out, 'problems', clash[0], 'font', clash[1], L.map((l) => [l.t, l.big, l.sub].join(' | ')))
