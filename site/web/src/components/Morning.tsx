import { useRef, useState } from 'react'
import { BUY, DAYS, GAP, LIMIT, NONE, WAY, date, inr, type Way } from '../lib/model.ts'
import { NAMES, SAY, type Lang } from '../i18n/index.ts'
import { glide, line } from '../lib/draw.ts'
import { calm, useBeforePaint } from '../lib/useMedia.ts'

const TONGUES = Object.entries(NAMES) as [Lang, string][]
const WAYS: Way[] = ['chase', 'cash', 'hold']
const G = { w: 420, h: 236, x: 12, dx: 19.6, lim: 92, s: 0.00026 }

const money = inr(GAP.over)
/** The words around the figure, in each language. Kannada and Hindi are drafts. */
const PLAIN = {
  en: { left: (x: string) => `${x} left`, over: (x: string) => `${x} over`, exact: 'Exactly at the limit', none: 'if you do nothing', chase: 'if Buyer A pays by Monday', cash: `with ${money} arranged by Monday`, hold: (d: number) => `at the lowest, on ${date(d)}`, limit: 'Limit', day: 'Mon 18 Jan', sample: 'Sample figures' },
  kn: { left: (x: string) => `${x} ಉಳಿದಿದೆ`, over: (x: string) => `${x} ಹೆಚ್ಚು`, exact: 'ಮಿತಿಗೆ ಸರಿಯಾಗಿ', none: 'ಏನೂ ಮಾಡದಿದ್ದರೆ', chase: 'ಖರೀದಿದಾರ A ಸೋಮವಾರದೊಳಗೆ ಪಾವತಿಸಿದರೆ', cash: `ಸೋಮವಾರದೊಳಗೆ ${money} ಹೊಂದಿಸಿದರೆ`, hold: (d: number) => `ಅತಿ ಕಡಿಮೆ, ${d} ಜನವರಿ`, limit: 'ಮಿತಿ', day: 'ಸೋಮ 18 ಜನ', sample: 'ಮಾದರಿ ಅಂಕಿಗಳು' },
  hi: { left: (x: string) => `${x} बाकी`, over: (x: string) => `${x} ज़्यादा`, exact: 'ठीक लिमिट पर', none: 'अगर कुछ न करें', chase: 'अगर खरीदार A सोमवार तक भुगतान करे', cash: `सोमवार तक ${money} का इंतज़ाम करने पर`, hold: (d: number) => `सबसे कम, ${d} जनवरी`, limit: 'लिमिट', day: 'सोम 18 जन', sample: 'नमूना आँकड़े' },
}
/** What the sheet says about a plan: the room at its tightest day. */
function reading(pick: Way | '', w: (typeof PLAIN)[Lang]) {
  const v = pick ? WAY[pick] : NONE, top = Math.max(...v), left = LIMIT - top
  return { left, big: left ? (left > 0 ? w.left : w.over)(inr(left)) : w.exact, under: pick === 'hold' ? w.hold(DAYS[v.indexOf(top)]) : w[pick || 'none'] }
}

function Lines({ pick, w: say }: { pick: Way | ''; w: (typeof PLAIN)[Lang] }) {
  const group = useRef<SVGGElement>(null), now = useRef(NONE), { w, h, x, dx, lim } = G
  const path = (v: number[]) => line(v.map((u, i) => [(x + i * dx).toFixed(1), (lim - (u - LIMIT) * G.s).toFixed(1)])), end = x + 20 * dx
  const pen = (v: number[]) => {
    now.current = v; const [paid, area, hot] = group.current!.children as unknown as SVGPathElement[], d = path(v), over = Math.max(...v) > LIMIT
    paid.setAttribute('d', d); hot.setAttribute('d', d); area.setAttribute('d', `${d}L${end} ${lim}L${x} ${lim}Z`); hot.style.display = area.style.display = over ? '' : 'none'
  }
  const to = pick ? WAY[pick] : NONE
  useBeforePaint(() => pen(to), [])
  useBeforePaint(() => { if (now.current === to) return; if (calm()) return pen(to); return glide(now.current, to, 85, pen) }, [pick])
  return (
    <svg id="pad" viewBox={`0 0 ${w} ${h}`} aria-hidden="true">
      <defs><clipPath id="po"><rect width={w} height={lim} /></clipPath></defs>
      <path className="limit" d={`M${x} ${lim}H${end}`} /><text x={x} y={lim - 10}>{say.limit} {inr(LIMIT)}</text>
      <path className="was" d={pick ? path(NONE) : ''} />
      <g ref={group} fill="none"><path className="line" /><path className="area" clipPath="url(#po)" /><path className="over" clipPath="url(#po)" /></g>
      <path className="drop" d={`M${x + (BUY - 11) * dx} ${lim}V${h - 30}`} /><text x={x + (BUY - 11) * dx} y={h - 8} textAnchor="middle">{say.day}</text>
    </svg>
  )
}

export default function Morning() {
  const [lang, setLang] = useState<Lang>('en'), [pick, setPick] = useState<Way | ''>('chase'), [spoken, setSpoken] = useState('')
  const m = SAY[lang], [title, text, tail] = pick ? m[pick].next : m.none, w = PLAIN[lang], r = reading(pick, w)
  const choose = (a: Way) => { const next = pick === a ? '' : a, n = reading(next, w); setPick(next); setSpoken(`${n.big} ${n.under}`) }
  return (
    <section className="msg" id="message" aria-labelledby="h3">
      <div className="wrap">
        <div className="say">
          <h2 id="h3">One message at 6:58 AM.</h2>
          <p>It is ready in Ripple when you wake. This one sees the short day four days early and names three ways out. Pick one and the line moves. Pick Chase and you send Buyer A the reminder yourself.</p>
          <div className="tongue" role="group" aria-label="Message language">
            {TONGUES.map(([l, name]) => <button key={l} data-l={l} lang={l === 'en' ? undefined : l} aria-pressed={lang === l} onClick={() => setLang(l)}>{name}</button>)}
          </div>
          {lang !== 'en' && <p className="draft">Draft translation, not yet checked by a native speaker.</p>}
        </div>
        <div className="phone">
          <header><b>Ripple</b><span>Sample message</span></header>
          <div className="bub" id="bub" lang={lang}>
            <p id="lead">{m.lead}</p>
            {WAYS.map((a) => <button key={a} className="ans" data-a={a} aria-pressed={pick === a} onClick={() => choose(a)}><b>{m[a].name}</b>{m[a].text}{pick === a && <small>{r.big}, {r.under}</small>}</button>)}
            <p className="end"><span id="end">{m.end}</span><time>6:58 AM</time></p>
          </div>
        </div>
        <div className="answer">
          <div lang={lang} className={`leaf${r.left < 0 ? ' short' : ''}`}><p id="pt">{r.big}</p><p id="ps">{r.under}</p><Lines pick={pick} w={w} /><p className="sample">{w.sample}</p></div>
          <div className="next" id="next" aria-live="polite" lang={lang}><b>{title}</b><p>{text}</p>{tail && <small>{tail}</small>}</div>
        </div>
        <div className="sr" aria-live="polite" id="said">{spoken}</div>
      </div>
    </section>
  )
}
