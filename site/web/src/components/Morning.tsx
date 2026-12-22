import { useRef, useState } from 'react'
import { BUY, DAYS, GAP, LIMIT, NONE, WAY, date, inr, room, type Way } from '../lib/model.ts'
import { NAMES, SAY, type Lang } from '../i18n/index.ts'
import { edge, glide, line } from '../lib/draw.ts'
import { calm, useBeforePaint, useScreen } from '../lib/useMedia.ts'
import Picture from './Picture.tsx'
import Stamp from './Stamp.tsx'
import Thread from './Thread.tsx'

const TONGUES = Object.entries(NAMES) as [Lang, string][]
const WAYS: Way[] = ['cash', 'chase', 'hold']
const WIDE = { w: 396, h: 552, x: 26, dx: 17.2, lim: 196, s: 0.00033, sw: 9, b: 366, f: 17, tag: 15, head: 44, small: 19, y1: 62, y2: 92 }
const SMALL = { w: 352, h: 264, x: 18, dx: 15.8, lim: 88, s: 0.00022, sw: 6.5, b: 200, f: 14.5, tag: 14.2, head: 27, small: 15.5, y1: 31, y2: 51 }

/** What the sheet says about a plan: the room at its tightest day. */
function reading(pick: Way | '') {
  const v = pick ? WAY[pick] : NONE, top = Math.max(...v), left = LIMIT - top
  const under = pick === 'cash' ? `with ${inr(GAP.over)} arranged by Monday` : pick === 'chase' ? 'if Buyer A pays by Monday' : pick === 'hold' ? `at the lowest, on ${date(DAYS[v.indexOf(top)])}` : 'if you do nothing. Tap an answer.'
  return { left, big: left ? room(left) : 'Exactly at the limit', under }
}

function Sheet({ pick, phone }: { pick: Way | ''; phone: boolean }) {
  const g = phone ? SMALL : WIDE, { w, h, x, dx, lim, sw, b, f } = g
  const lines = useRef<SVGGElement>(null), now = useRef(NONE)
  const path = (v: number[]) => line(v.map((u, i) => [(x + i * dx).toFixed(1), (lim - (u - LIMIT) * g.s).toFixed(1)]))
  const pen = (v: number[]) => {
    now.current = v
    const [paid, hot] = lines.current!.children as unknown as SVGPathElement[]
    paid.setAttribute('d', path(v)); hot.setAttribute('d', path(v)); hot.style.display = Math.max(...v) > LIMIT ? '' : 'none'
  }
  const to = pick ? WAY[pick] : NONE
  useBeforePaint(() => pen(to), [phone])
  useBeforePaint(() => { if (now.current === to) return; if (calm()) return pen(to); return glide(now.current, to, 85, pen) }, [pick])
  const r = reading(pick), nothing = pick ? path(NONE) : ''
  return (
    <svg id="pad" viewBox={`0 0 ${w} ${h}`}>
      <defs><clipPath id="po"><rect width={w} height={lim} /></clipPath><clipPath id="pu"><rect y={lim} width={w} height={h} /></clipPath></defs>
      <path d={`M${x - 8} ${lim + 1}L${w * 0.42} ${lim - 1}L${w - 16} ${lim}L${w - 14} ${b - 2}L${w * 0.6} ${b + 1}L${x - 9} ${b - 1}Z`} fill="#2c6a50" />
      <g dangerouslySetInnerHTML={{ __html: edge(w - 14 - g.tag * 8.9, lim, g.tag, '#F6EFDF') }} />
      <text x={x + (BUY - 11) * dx} y={b - f * 0.6} fontSize={f} fontWeight="560" fill="#F6EFDF">Mon 18 Jan</text>
      <g fill="none" strokeWidth={sw * 0.3} strokeDasharray={`${sw * 0.8} ${sw * 0.7}`}><path d={nothing} stroke="#FFF8E8" clipPath="url(#pu)" /><path d={nothing} stroke="#A92B17" clipPath="url(#po)" /></g>
      <g ref={lines} fill="none" strokeWidth={sw} strokeLinejoin="round"><path stroke="#FFC152" /><path stroke="#C4260F" clipPath="url(#po)" /></g>
      <text id="pt" x={x - 6} y={b + g.y1} fontSize={g.head} fontWeight="750" fill={r.left < 0 ? '#A92B17' : '#14503B'}>{r.big}</text>
      <text id="ps" x={x - 6} y={b + g.y2} fontSize={g.small} fontWeight="560" fill="#0B2E22">{r.under}</text>
    </svg>
  )
}

export default function Morning() {
  const screen = useScreen(), [lang, setLang] = useState<Lang>('en'), [pick, setPick] = useState<Way | ''>(''), [spoken, setSpoken] = useState('')
  const m = SAY[lang], [title, text, tail] = pick ? m[pick].next : m.none
  const choose = (a: Way) => { const next = pick === a ? '' : a, r = reading(next); setPick(next); setSpoken(`${r.big} ${r.under}`) }
  return (
    <section className="msg" id="message" aria-labelledby="h3">
      <i className="edge" aria-hidden="true" />
      <div className="say">
        <h2 id="h3" data-brush="">One message at 6:58 AM.</h2>
        <p><span className="wide">Ripple writes this each morning. You press send. Here it spots the gap four days early and names three ways out. Tap one: the sheet moves, and the next step is ready below.</span><span className="slim">Ripple writes it. You press send. Tap an answer and the sheet moves.</span></p>
        <div className="tongue" role="group" aria-label="Message language">
          {TONGUES.map(([l, name]) => <button key={l} data-l={l} lang={l === 'en' ? undefined : l} aria-pressed={lang === l} onClick={() => setLang(l)}>{name}</button>)}
        </div>
      </div>
      <div className="pic">
        <Picture wide="d" phone="dp" />
        <Thread h={860} th={1140} wide="M924 0V505L1010 545M1354 522L1428 500V860" tall="M8 0V338L36 356M352 354L382 344V1140" />
        <div className="screen"><header><b>Ripple</b><span>Sample message</span></header>
          <div className="bub" id="bub" lang={lang}>
            <p id="lead">{m.lead}</p>
            {WAYS.map((a) => <button key={a} className="ans" data-a={a} aria-pressed={pick === a} onClick={() => choose(a)}><b>{m[a].name}</b>{m[a].text}</button>)}
            <p><span id="end">{m.end}</span><time>6:58 AM</time></p>
          </div>
        </div>
        <div className="next" id="next" aria-live="polite" lang={lang}><b>{title}</b><p>{text}</p><small>{tail}</small></div>
        <div className="sheet" aria-hidden="true">{screen && <Sheet pick={pick} phone={screen.phone} />}<Stamp /></div>
        <div className="sr" aria-live="polite" id="said">{spoken}</div>
      </div>
    </section>
  )
}
