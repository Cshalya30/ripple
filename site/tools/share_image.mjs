// The picture people see when they share the link. From site/tools, with the website running: node share_image.mjs <address> ../web/public/og-image.png
import { chromium } from 'playwright-core'
const [url, out] = process.argv.slice(2), b = await chromium.launch({ channel: 'chrome' }), p = await b.newPage({ viewport: { width: 1200, height: 630 } })
await p.route('**/*agentation*', (r) => r.abort()); await p.goto(url); await p.setContent(`<base href="${url}"><style>@font-face{font-family:R;src:url(${url}/fonts/GoogleSans.woff2);font-weight:400 700}
*{box-sizing:border-box}body{margin:0;width:1200px;height:630px;position:relative;overflow:hidden;background:#06170F;color:#F6EFDF;font-family:R}img.l{position:absolute;width:1440px;left:-120px;top:-100px}
i{position:absolute;inset:0;background:linear-gradient(90deg,rgba(6,23,15,.93),rgba(6,23,15,.78) 34%,transparent 66%),linear-gradient(0deg,rgba(6,23,15,.6),transparent 30%)}div{position:absolute;left:66px}</style>
<img class="l" src="${url}/img/v/wide-2000.avif"><i></i><img src="${url}/img/logo.svg" style="position:absolute;left:66px;top:54px;height:58px">
<div style="top:180px;font-size:78px;line-height:1.02;letter-spacing:-.035em;font-weight:500">See the day your<br>bank limit breaks.</div><div style="top:370px;font-size:28px">And three ways out: Chase, Cash or Hold.</div><div style="top:558px;font-size:23px;opacity:.85">Sample factory, sample figures</div>
<div style="left:auto;right:64px;top:450px;padding:18px 26px 20px;border-radius:24px;background:linear-gradient(160deg,#A82A16,#6A1408)"><span style="font-size:22px;color:#FFE3DA">Mon 18 Jan</span><br><span style="font-size:50px;line-height:1.15;letter-spacing:-.03em;font-weight:500">₹1,39,550 over</span></div>`)
await p.evaluate(() => Promise.all([document.fonts.load('40px R'), ...[...document.images].map((i) => i.decode())])); await p.waitForTimeout(300); await p.screenshot({ path: out }); await b.close()
