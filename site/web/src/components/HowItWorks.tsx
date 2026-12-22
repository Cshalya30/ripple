import { useEffect, useRef, useState, type CSSProperties, type KeyboardEvent, type PointerEvent } from 'react'
import { flushSync } from 'react-dom'
import { AMOUNT, BUY, DUE, LATE, LIMIT, ORDER, USED_TODAY, comesIn, comesInOn, date, inr, outcome, room, used, weekday, type Outcome } from '../lib/model.ts'
import { edge, glide, line } from '../lib/draw.ts'
import { calm, useBeforePaint, useScreen } from '../lib/useMedia.ts'
import Picture from './Picture.tsx'

type Step = 'guess' | 'told' | 'try'
const FIRST_GUESS = 330_000, START = used(AMOUNT, LATE)
const days = (n: number) => `${n} day${n > 1 ? 's' : ''}`

/** Where things sit in the picture, in the picture's own pixels. `lim` is the height of the painted edge. */
function geometry(phone: boolean, mid: boolean) {
  const g = phone ? { k: 'q', w: 390, h: 720, tall: 844, x0: 20, dx: 17.5, lim: 290, s: 0.0003, sw: 6.5, f: 14.5, ax: 462, ax2: 25 }
    : { k: 'h', w: 1440, h: 900, tall: 900, x0: 60, dx: 42, lim: 330, s: 0.00045, sw: 12, f: mid ? 26 : 18, ax: mid ? 578 : 568, ax2: 21 }
  return { ...g, phone, X: (d: number) => g.x0 + (d - 11) * g.dx, Y: (u: number) => g.lim - (u - LIMIT) * g.s }
}
type Geometry = ReturnType<typeof geometry>
const path = (g: Geometry, v: number[], from = 11) => line(v.map((u, i) => [g.X(from + i).toFixed(1), g.Y(u).toFixed(1)]))

/** The two sentences for a case. */
const words = (o: Outcome, amount: number, late: number) => o.over > 0
  ? [`Buy: ${inr(o.over)} over the limit. Wait: ${ORDER} slips ${days(o.slip)}.`, comesIn(o.buy, amount, late) ? `Waiting works because ${comesInOn(o.buy, amount, late)}.` : `Waiting means the steel comes on ${date(o.buy)}.`]
  : [`You buy the steel with ${inr(o.over)} to spare.`, late ? `The payment is in by ${date(DUE + late)}, so nothing slips.` : 'The payment is on time, so nothing slips.']

export default function HowItWorks() {
  const screen = useScreen(), g = screen && geometry(screen.phone, screen.mid)
  const [step, setStep] = useState<Step>('guess'), [guess, setGuess] = useState(FIRST_GUESS), [touched, setTouched] = useState(false)
  const [amount, setAmount] = useState(AMOUNT), [late, setLate] = useState(LATE)
  const [painting, setPainting] = useState(false) // the answer is still being painted, so the wall must not give it away
  const [told, setTold] = useState(['', '']), [spoken, setSpoken] = useState('')
  const chart = useRef<SVGSVGElement>(null), dot = useRef<HTMLButtonElement>(null), amt = useRef<HTMLInputElement>(null), lateBy = useRef<HTMLInputElement>(null), big = useRef<HTMLParagraphElement>(null)
  const now = useRef(START), stop = useRef(() => {}), drag = useRef<((y: number) => void) | null>(null)

  const o = outcome(amount, late), shown = step !== 'guess' && !painting, bad = shown && o.over > 0
  const [res, res2] = words(o, amount, late)

  const lineTo = (v: number[]) => {
    now.current = v; if (!chart.current || !g) return
    chart.current.querySelectorAll('.ln').forEach((e) => e.setAttribute('d', path(g, v)))
    chart.current.querySelector<SVGElement>('#hot')!.style.display = Math.max(...v) > LIMIT ? '' : 'none'
  }
  const brush = (d: number) => g && chart.current?.querySelector('#brush')?.setAttribute('width', String(d >= 31 ? g.w : g.X(d)))
  useBeforePaint(() => { lineTo(now.current); brush(step === 'guess' ? 14 : 31) }, [screen])
  useEffect(() => () => stop.current(), [])

  // guess: drag the dot up or down, or use the arrow keys
  const guessAt = (v: number) => { setGuess(Math.max(-300_000, Math.min(500_000, Math.round(v / 10_000) * 10_000))); setTouched(true) }
  const down = (e: PointerEvent<HTMLButtonElement>) => {
    if (!g) return
    e.currentTarget.setPointerCapture(e.pointerId)
    const r = chart.current!.getBoundingClientRect(), k = g.h / r.height, off = (e.clientY - r.top) * k - g.Y(LIMIT - guess)
    drag.current = (y) => guessAt(((y - r.top) * k - off - g.lim) / g.s)
  }
  const key = (e: KeyboardEvent) => {
    const by = ({ ArrowUp: -10_000, ArrowRight: -10_000, ArrowDown: 10_000, ArrowLeft: 10_000, PageUp: -50_000, PageDown: 50_000 } as Record<string, number>)[e.key]
    if (by) { e.preventDefault(); guessAt(guess + by) }
  }
  // reveal: the brush paints on from today; the lamp goes out as it passes the 18th
  const show = () => {
    const first = outcome(AMOUNT, LATE), w = words(first, AMOUNT, LATE), off = Math.abs(-first.over - guess), quiet = calm()
    const reply = !touched ? '' : off <= 20_000 ? 'Good guess. ' : `You guessed ${room(guess)}. `
    lineTo(START)
    flushSync(() => {
      setAmount(AMOUNT); setLate(LATE); setStep('told'); setPainting(!quiet)
      setTold([w[0], `${reply}${w[1]} Paid on time, you buy it with ${inr(outcome(0, 0).over)} to spare and neither happens.`])
    })
    big.current!.focus({ preventScroll: true })
    if (quiet) return brush(31)
    const t0 = performance.now(); let hit = false, id = 0
    const go = (t: number) => {
      const k = Math.min(1, (t - t0) / 1700), e = k < 0.5 ? 2 * k * k : 1 - (2 - 2 * k) ** 2 / 2, d = 14 + 17 * e
      brush(d); if (!hit && d >= BUY) { hit = true; setPainting(false) }
      if (k < 1) id = requestAnimationFrame(go)
    }
    id = requestAnimationFrame(go)
    stop.current = () => { cancelAnimationFrame(id); setPainting(false); brush(31) }
  }
  const own = () => { stop.current(); stop.current = () => {}; flushSync(() => { setAmount(AMOUNT); setLate(LATE); setStep('try') }); amt.current!.focus({ preventScroll: true }) }
  const change = (a: number, n: number) => {
    setAmount(a); setLate(n); stop.current()
    if (calm()) lineTo(used(a, n)); else stop.current = glide(now.current, used(a, n), 45, lineTo)
  }
  const again = () => {
    stop.current(); stop.current = () => {}; lineTo(START); brush(14)
    flushSync(() => { setAmount(AMOUNT); setLate(LATE); setGuess(FIRST_GUESS); setTouched(false); setStep('guess') })
    dot.current!.focus({ preventScroll: true })
  }
  // read out once, when the slider is let go
  useEffect(() => {
    const say = () => setSpoken(`${res} ${res2}`), both = [amt.current!, lateBy.current!]
    both.forEach((e) => e.addEventListener('change', say))
    return () => both.forEach((e) => e.removeEventListener('change', say))
  }, [res, res2])

  const slide = (v: number, min: number, max: number) => ({ '--f': `${((v - min) / (max - min)) * 100}%` }) as CSSProperties
  const lateText = late === 1 ? '1 day' : `${late} days`
  const spot = g ? { left: `${(g.X(BUY) / g.w) * 100}%`, top: `${(g.Y(LIMIT - guess) / g.h) * 100}%` } : undefined
  return (
    <section className={`how${bad ? ' late' : ' works'}`} id="how" data-step={step} aria-labelledby="h2">
      <div className="pic">
        <Picture wide="h_off" phone="hp_off" />
        <Picture wide="h_on" phone="hp_on" className="on" />
        <i className="edge" aria-hidden="true" />
        <svg id="chart" ref={chart} aria-hidden="true" viewBox={g ? `0 0 ${g.w} ${g.h}` : undefined}>
          {g && <Chart g={g} step={step} guess={guess} amount={amount} late={late} o={o} shown={shown} bad={bad} />}
        </svg>
        <span className="tag" id="tagS" style={{ '--x': 1015, '--m': 112 } as CSSProperties}>{!shown ? 'Steel on the rack' : bad ? `Wait: ${g?.phone ? '' : 'steel on '}${weekday(o.buy).slice(0, 3)} ${o.buy} Jan` : 'Steel bought on time'}</span>
        <span className="tag" id="tagO" style={{ '--x': 1262, '--m': 274 } as CSSProperties}>{!shown ? 'Order SO-0112' : bad ? `Wait: ${g?.phone ? '' : 'SO-0112 '}${days(o.slip)} late` : 'SO-0112 on time'}</span>
        <h2 id="h2" data-brush="">Guess what one late payment does.</h2>
        <button className={`dot${guess < 0 ? ' no' : ''}`} id="dot" ref={dot} role="slider" aria-orientation="vertical" aria-label="Your guess for Monday 18 January" aria-valuemin={-300000} aria-valuemax={500000}
          aria-valuenow={guess} aria-valuetext={room(guess)} hidden={!g || step !== 'guess'} style={spot}
          onPointerDown={down} onPointerMove={(e) => drag.current?.(e.clientY)} onPointerUp={() => { drag.current = null }} onPointerCancel={() => { drag.current = null }} onKeyDown={key}><b>{room(guess)}</b></button>
      </div>
      <div className="panel">
        <div className="s1"><p>A buyer owes you ₹1,45,000 tomorrow. It will come 12 days late. On Monday 18 January a steel lot for ₹3,20,000 is due. Drag the dot to where you think your account will be that day.</p><button className="gold" id="show" onClick={show}>Show me</button></div>
        <div className="s2"><p className="big" id="told" ref={big} tabIndex={-1}>{told[0]}</p><p id="told2">{told[1]}</p><button className="gold" id="own" onClick={own}>Try your own numbers</button></div>
        <div className="s3">
          <div className="sliders">
            <p className="ask">If <Blank id="amtT" label="Late payment, in rupees" value={amount} min={25_000} max={300_000} show={inr} set={(v) => change(v, late)} /> comes <Blank id="daysT" label="Days late" value={late} min={0} max={16} show={(v) => String(v)} set={(v) => change(amount, v)} /> {late === 1 ? 'day' : 'days'} late:</p>
            <div><input ref={amt} type="range" id="amt" aria-label="Late payment" min="25000" max="300000" step="5000" value={amount} aria-valuetext={inr(amount)} style={slide(amount, 25_000, 300_000)} onChange={(e) => change(+e.target.value, late)} /></div>
            <div><input ref={lateBy} type="range" id="days" aria-label="Comes late by" min="0" max="16" step="1" value={late} aria-valuetext={lateText} style={slide(late, 0, 16)} onChange={(e) => change(amount, +e.target.value)} /></div>
          </div>
          <p className="big" id="res">{res}</p><p id="res2">{res2}</p>
          <p className="foot">This daily sum works on sample data, not yet proven with a real factory. <button className="link" id="again" onClick={again}>Start again</button></p>
        </div>
        <div className="sr" aria-live="polite" id="live">{spoken}</div>
      </div>
    </section>
  )
}

/** A figure you can type over inside a sentence. It changes the sum as you type and tidies itself when you leave it. */
function Blank({ id, label, value, min, max, show, set }: { id: string; label: string; value: number; min: number; max: number; show: (v: number) => string; set: (v: number) => void }) {
  const [text, setText] = useState<string | null>(null), shown = text ?? show(value)
  const read = (t: string) => { setText(t); const n = parseInt(t.replace(/[^\d]/g, ''), 10); if (n >= min && n <= max) set(n) }
  const leave = () => { if (text !== null) { const n = parseInt(text.replace(/[^\d]/g, ''), 10); if (!Number.isNaN(n)) set(Math.max(min, Math.min(max, n))) } setText(null) }
  return <input className="blank" id={id} name={id} type="text" inputMode="numeric" autoComplete="off" aria-label={`${label}, from ${show(min)} to ${show(max)}`} value={shown} style={{ width: `${Math.max(shown.length, 2) * 0.56 + 0.7}em` }}
    onChange={(e) => read(e.target.value)} onFocus={(e) => e.target.select()} onBlur={leave} onKeyDown={(e) => { if (e.key === 'Enter') e.currentTarget.blur() }} />
}

/** Everything painted on the wall. The money line itself (.ln) and the brush are moved by the parent, frame by frame. */
function Chart({ g, step, guess, amount, late, o, shown, bad }: { g: Geometry; step: Step; guess: number; amount: number; late: number; o: Outcome; shown: boolean; bad: boolean }) {
  const { k, w, h, X, Y, lim, sw, f, ax, phone, tall } = g, fill = (c: string) => `url(#${k}_${c})`, cream = fill('cream')
  const y = Y(LIMIT - guess), paid = DUE + late, note = paid >= g.ax2, x = X(paid)
  return (
    <>
      <defs>
        {['gold', 'red', 'cream'].map((c) => <pattern key={c} id={`${k}_${c}`} patternUnits="userSpaceOnUse" width={w} height={tall}><image href={`/img/${phone ? 'hp' : 'h'}_${c}.avif`} width={w} height={tall} /></pattern>)}
        <clipPath id="over"><rect width={w} height={lim} /></clipPath><clipPath id="seen"><rect id="brush" height={h} /></clipPath>
      </defs>
      <g fill={cream} fontWeight="700">
        <g dangerouslySetInnerHTML={{ __html: edge(phone ? 12 : 56, lim - (phone ? 8.5 : 17), phone ? 14 : 26, cream) }} />
        <text x={phone ? 14 : 56} y={lim + f * (phone ? 1.6 : 1.75)} fontSize={f} fontWeight="500">Sample figures</text>
      </g>
      <g fill={cream} fontSize={f} fontWeight="560">
        <path d={`M${X(14)} ${ax - f * 1.9}v${f * 0.6}`} stroke={cream} strokeWidth="2" /><text x={X(14)} y={ax} textAnchor="middle">Today</text>
        <path d={`M${X(BUY)} ${ax - f * 1.9}v${f * 0.6}`} stroke={cream} strokeWidth="2" /><text x={X(BUY)} y={ax} textAnchor={phone ? 'start' : 'middle'} dx={phone ? -8 : undefined}>{phone ? 'Mon 18 Jan' : 'Mon 18 January'}</text>
      </g>
      <g clipPath="url(#seen)">
        <path id="plan" d={path(g, used(0, 0).slice(3), 14)} fill="none" stroke={cream} strokeWidth={sw * 0.3} strokeDasharray={`${sw * 0.9} ${sw * 0.7}`} />
        <text x={X(phone ? 20.4 : 21)} y={Y(3_814_550) + f * (phone ? 1.75 : 1.9)} fontSize={f} fontWeight="560" fill={cream}>{phone ? 'On time' : 'If paid on time'}</text>
        <path className="lead" d={phone ? `M${X(31)} ${Y(3_560_550)}L381 ${Y(3_560_550) + 14}V${h}` : `M${X(31)} ${Y(3_560_550)}V${h}`} fill="none" stroke={fill('gold')} strokeWidth={phone ? 5.5 : 9} strokeLinejoin="round" />
        <g fill="none" strokeWidth={sw} strokeLinejoin="round"><path className="ln" stroke={fill('gold')} /><path className="ln" id="hot" clipPath="url(#over)" stroke={fill('red')} /></g>
      </g>
      <circle cx={X(14)} cy={Y(USED_TODAY)} r={sw * 0.72} fill={fill('gold')} />
      <path id="hunch" d={step === 'guess' ? `M${X(14)} ${Y(USED_TODAY)}L${X(BUY)} ${y}` : ''} fill="none" stroke={fill('gold')} strokeWidth={sw * 0.4} strokeDasharray={`${sw * 0.2} ${sw * 0.75}`} strokeLinecap="round" />
      <circle id="ring" cx={X(BUY)} cy={y} r={sw * 0.95} fill="none" stroke={cream} strokeWidth={sw * 0.3} style={{ display: step === 'told' ? undefined : 'none' }} />
      <text id="peak" x={X(BUY) + (phone ? 7 : 0)} style={{ textAnchor: phone ? 'start' : 'middle' }} y={Y(LIMIT + Math.max(o.over, 0)) - sw * 1.4} fontSize={f * 1.5} fontWeight="750" fill="#82150A">{bad ? `Buy: ${room(-o.over)}` : ''}</text>
      <g id="paid" fill={cream} style={{ display: shown && late ? undefined : 'none' }}>
        <circle cx={x} cy={Y(used(amount, late)[paid - 11])} r={sw * 0.85} fill="#F6EFDF" />
        <path d={note ? `M${x} ${ax - f * 1.9}v${f * 0.6}` : ''} stroke={cream} strokeWidth="2" />
        <text x={paid > 28 ? Math.min(x + 40, X(31) - sw) : x} y={ax} textAnchor={paid > 28 ? 'end' : 'middle'} fontSize={f} fontWeight="560">{note ? `Paid ${weekday(paid).slice(0, 3)} ${paid} Jan` : ''}</text>
      </g>
    </>
  )
}
