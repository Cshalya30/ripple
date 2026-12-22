import { useEffect, useRef, useState, type CSSProperties } from 'react'
import { AMOUNT, GAP, LATE, ORDER, comesInOn, inr } from '../lib/model.ts'
import { PHONE, calm } from '../lib/useMedia.ts'
import cuts from '../data/signs.json' with { type: 'json' }

// What each sign says on its back. Places are % of the picture, laptop then phone; they come from the render (signs_desktop.json, signs_phone.json).
// `pin` is the hook a sign swings from. `back` is how wide, how tall and how far left the turned sign is, in % of the board, on tablet then phone, so its words fit.
const SIGNS = [
  { front: 'Payment late: ₹1,45,000, 12 days', head: 'Chase this buyer first', text: 'The next steel lot depends on this money.', at: [55.0, 8.3, 17.1, 17.8], phone: [1.1, 47.4, 37.8, 11.4], pin: [63.5, -7.5, 20, 47.2], back: [158, 146, 0, 159, 128, 1], turn: '-0.5deg' },
  { front: 'Steel due: ₹3,20,000', head: 'Arrange the cash', text: `Find ${inr(GAP.over)} by Monday and neither sign below happens.`, at: [73.2, 8.3, 17.1, 17.8], phone: [41.1, 47.4, 37.8, 11.4], pin: [81.7, -7.5, 60, 47.2], back: [158, 146, -8, 159, 128, -12], turn: '0.4deg' },
  { front: `If you wait: order slips ${GAP.slip} days`, head: 'If you wait', text: `Order ${ORDER} leaves ${GAP.slip} days late, but you stay inside the limit: ${comesInOn(GAP.buy, AMOUNT, LATE)}.`, at: [64.1, 33.1, 17.1, 17.8], phone: [21.0, 62.3, 37.9, 11.4], pin: [73.8, 25.4, 41.8, 58.4], back: [158, 146, 0, 159, 128, 0], turn: '0.5deg' },
  { front: `If you buy: limit crossed, ${inr(GAP.over)} short`, head: 'If you buy', text: `The order leaves on time, but you go ${inr(GAP.over)} over the limit.`, at: [82.4, 33.3, 17.1, 17.8], phone: [61.1, 62.4, 37.9, 11.4], pin: [89.7, 25.4, 78.2, 58.4], back: [158, 146, -60, 159, 128, -63], turn: '-1.6deg', red: true },
]
const cut = (box: number[], at: number[]) => { // where the board sits inside its cut-out picture, in %
  const l = ((at[0] - .35 - box[0]) / box[2]) * 100, t = ((at[1] - .5 - box[1]) / box[3]) * 100, r = l + ((at[2] + .7) / box[2]) * 100, b = t + ((at[3] + 1) / box[3]) * 100
  const c = (v: number) => Math.max(0, Math.min(100, v)).toFixed(2) + '%'
  return { board: `inset(${c(t)} ${c(100 - r)} ${c(100 - b)} ${c(l)})`, rest: `polygon(evenodd,0 0,100% 0,100% 100%,0 100%,0 0,${c(l)} ${c(t)},${c(r)} ${c(t)},${c(r)} ${c(b)},${c(l)} ${c(b)},${c(l)} ${c(t)})`, mid: `${((l + r) / 2).toFixed(2)}%` }
}

export default function Signs() {
  const [open, setOpen] = useState(-1), hangs = useRef<(HTMLDivElement | null)[]>([]), push = useRef<(i: number, by: number) => void>(() => {})
  useEffect(() => {
    const close = (e: Event) => { if (!(e instanceof KeyboardEvent) || e.key === 'Escape') setOpen(-1) }
    addEventListener('keydown', close); addEventListener('ripple:film', close)
    return () => { removeEventListener('keydown', close); removeEventListener('ripple:film', close) }
  }, [])
  // Four real pendulums: a push starts them, gravity and air stop them, always within five seconds (WCAG 2.2.2). Signs 3 and 4 hang from sign 2, so its swing moves them too.
  useEffect(() => {
    if (calm()) return
    const a = [0, 0, 0, 0], v = [0, 0, 0, 0], pull = [15, 15, 24, 24], air = [2.1, 2.1, 2.3, 2.3]; let id = 0, last = 0
    const step = (t: number) => {
      const dt = Math.min(.032, (t - last) / 1000 || .016); last = t
      const f = a.map((x, i) => -pull[i] * x - air[i] * v[i]); f[2] -= f[1] * .55; f[3] -= f[1] * .5
      let busy = false
      a.forEach((_, i) => { v[i] += f[i] * dt; a[i] += v[i] * dt; busy ||= Math.abs(a[i]) + Math.abs(v[i]) > .05; hangs.current[i]!.style.transform = `rotate(${a[i].toFixed(3)}deg)` })
      if (busy && !document.documentElement.classList.contains('rolling')) id = requestAnimationFrame(step)
      else { id = 0; a.fill(0); v.fill(0); hangs.current.forEach((h) => { h!.style.transform = '' }) }
    }
    push.current = (i, by) => { v[i] = Math.max(-7, Math.min(7, v[i] + by)); if (!id) { last = performance.now(); id = requestAnimationFrame(step) } }
    const gust = setTimeout(() => { push.current(0, 3); push.current(1, 4) }, 700)
    return () => { cancelAnimationFrame(id); clearTimeout(gust) }
  }, [])
  const sign = (i: number, below?: React.ReactNode) => {
    const s = SIGNS[i], box = cuts.wide[i], small = cuts.phone[i], w = cut(box, s.at), p = cut(small, s.phone)
    const vars = Object.fromEntries(['x', 'y', 'w', 'h'].flatMap((k, n) => [[`--${k}`, `${s.at[n]}%`], [`--m${k}`, `${s.phone[n]}%`], [`--b${k}`, `${box[n]}%`], [`--c${k}`, `${small[n]}%`]]))
    const look = { ...vars, '--o': `${s.pin[0]}% ${s.pin[1]}%`, '--mo': `${s.pin[2]}% ${s.pin[3]}%`, '--rest': w.rest, '--mrest': p.rest, '--board': w.board, '--mboard': p.board, '--mid': w.mid, '--mmid': p.mid, '--r': s.turn, ...Object.fromEntries(s.back.map((b, n) => [`--k${n}`, `${b}%`])), '--q': `${((50 - s.back[2]) / s.back[0]) * 100}%`, '--mq': `${((50 - s.back[5]) / s.back[3]) * 100}%` }
    const img = (cls: string) => <picture><source media={PHONE} srcSet={`/img/p_s${i + 1}.avif`} /><img className={cls} src={`/img/a_s${i + 1}.avif`} alt="" width={cuts.px[i][0]} height={cuts.px[i][1]} fetchPriority="high" /></picture>
    const on = open === i
    return (
      <div className={`hang${on ? ' up' : ''}`} key={i} ref={(e) => { hangs.current[i] = e }} style={look as CSSProperties}>
        <div className={`sprite${on ? ' on' : ''}`} aria-hidden="true">{img('rest')}{img('board')}</div>
        <button className={`sign${s.red ? ' red' : ''}${on ? ' on' : ''}`} aria-expanded={on} aria-label={`${s.front}. ${s.head}. ${s.text}`} onClick={() => { setOpen(on ? -1 : i); push.current(i, i % 2 ? -3 : 3) }}
          onPointerEnter={(e) => { if (e.pointerType === 'mouse') push.current(i, e.movementX < 0 ? -4 : 4) }}>
          <span aria-hidden="true"><b>{s.head}</b>{s.text}</span>
        </button>
        {below}
      </div>
    )
  }
  return <>{sign(0)}{sign(1, <>{sign(2)}{sign(3)}</>)}</>
}
