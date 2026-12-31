import { useEffect, useRef, useState, type CSSProperties, type KeyboardEvent, type PointerEvent } from 'react'
import { flushSync } from 'react-dom'
import { AMOUNT, BUY, DUE, GAP, LATE, LIMIT, LOT, ORDER, USED_TODAY, comesIn, comesInOn, date, inr, outcome, room, used, weekday, type Outcome } from '../lib/model.ts'
import { glide, line } from '../lib/draw.ts'
import { calm, useBeforePaint, useScreen } from '../lib/useMedia.ts'

type Step = 'guess' | 'told' | 'try'
const FIRST_GUESS = 330_000, START = used(AMOUNT, LATE)
const PAID = outcome(0, 0)
const days = (n: number) => `${n} day${n > 1 ? 's' : ''}`

/** Where things sit in the drawing, in its own units. `lim` is the height of the bank limit. */
function geometry(phone: boolean) {
  const g = phone ? { w: 358, h: 372, x0: 14, dx: 16.4, lim: 128, s: 0.00031, sw: 3.2, f: 14.5, ax: 352 } : { w: 900, h: 470, x0: 24, dx: 42.4, lim: 158, s: 0.00041, sw: 4, f: 16, ax: 448 }
  return { ...g, phone, X: (d: number) => g.x0 + (d - 11) * g.dx, Y: (u: number) => g.lim - (u - LIMIT) * g.s }
}
type Geometry = ReturnType<typeof geometry>
const path = (g: Geometry, v: number[], from = 11) => line(v.map((u, i) => [g.X(from + i).toFixed(1), g.Y(u).toFixed(1)]))

/** The two sentences for a case. */
const words = (o: Outcome, amount: number, late: number) => o.over > 0
  ? [`Buy the steel: ${inr(o.over)} over the limit. Hold it: ${ORDER} leaves ${days(o.slip)} late.`, comesIn(o.buy, amount, late) ? `Holding works because ${comesInOn(o.buy, amount, late)}.` : `Holding means the steel comes on ${date(o.buy)}.`]
  : [`You buy the steel with ${inr(o.over)} to spare.`, late ? `The payment is in by ${date(DUE + late)}, so nothing slips.` : 'The payment is on time, so nothing slips.']

export default function HowItWorks() {
  const screen = useScreen(), g = screen && geometry(screen.phone)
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
    const hot = chart.current.querySelector<SVGElement>('#hot')!
    hot.style.display = Math.max(...v) > LIMIT ? '' : 'none'; hot.querySelector('.area')!.setAttribute('d', `${path(g, v)} L${g.X(31)} ${g.lim} L${g.X(11)} ${g.lim}Z`)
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
    const first = outcome(AMOUNT, LATE), off = Math.abs(-first.over - guess), quiet = calm()
    const reply = !touched ? `The dot was at ${room(guess)}. ` : off <= 20_000 ? 'Good guess. ' : `You guessed ${room(guess)}, so you were ${inr(off)} out. `
    lineTo(START)
    flushSync(() => {
      setAmount(AMOUNT); setLate(LATE); setStep('told'); setPainting(!quiet)
      setTold([`${inr(first.over)} over the limit on Monday 18 January.`, `${reply}Any one of these is enough:`])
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
      <div className="wrap">
        <div className="top">
          <h2 id="h2">Guess what one late payment does.</h2>
          <p>Before you see the answer, put your own guess on the line.</p>
        </div>
        <div className="sheet how-sheet">
          <div className="draw">
            <p className="flap">Bank money used, January 2027 <span className="sample">Sample figures</span></p>
            <div className="plot">
              <svg id="chart" ref={chart} aria-hidden="true" viewBox={g ? `0 0 ${g.w} ${g.h}` : '0 0 900 470'}>
                {g && <Chart g={g} step={step} guess={guess} amount={amount} late={late} o={o} shown={shown} bad={bad} />}
              </svg>
              <button className={`dot${guess < 0 ? ' no' : ''}`} id="dot" ref={dot} role="slider" aria-orientation="vertical" aria-label="Your guess for Monday 18 January" aria-valuemin={-300000} aria-valuemax={500000}
                aria-valuenow={guess} aria-valuetext={room(guess)} hidden={!g || step !== 'guess'} style={spot}
                onPointerDown={down} onPointerMove={(e) => drag.current?.(e.clientY)} onPointerUp={() => { drag.current = null }} onPointerCancel={() => { drag.current = null }} onKeyDown={key}><b>{room(guess)}</b></button>
            </div>
            <dl className="follow">
              <div><dt>Steel, {inr(LOT)}</dt><dd id="tagS">{!shown ? `Due ${weekday(BUY).slice(0, 3)} ${BUY} Jan` : bad ? `Hold: buy on ${weekday(o.buy).slice(0, 3)} ${o.buy} Jan` : 'Bought on time'}</dd></div>
              <div><dt>Order {ORDER}</dt><dd id="tagO">{!shown ? 'Needs that steel' : bad ? `Then leaves ${days(o.slip)} late` : 'Leaves on time'}</dd></div>
            </dl>
          </div>
          <div className="panel">
            <div className="s1"><p>A buyer owes you {inr(AMOUNT)} tomorrow. It will likely come {LATE} days late. On Monday 18 January a steel lot for {inr(LOT)} is due.</p><p className="ask">Drag the dot to where you think your account will be that day.</p><button className="btn" id="show" onClick={show}>Show me</button></div>
            <div className="s2"><p className="big" id="told" ref={big} tabIndex={-1}>{told[0]}</p><p id="told2">{told[1]}</p><dl><div><dt>Chase</dt><dd>Get the buyer to pay by Monday. You buy the steel with {inr(PAID.over)} to spare</dd></div><div><dt>Cash</dt><dd>Arrange {inr(GAP.over)} for two days</dd></div><div><dt>Hold</dt><dd>Buy on {weekday(GAP.buy)}. {ORDER} leaves {days(GAP.slip)} late</dd></div></dl><button className="btn" id="own" onClick={own}>Try your own numbers</button></div>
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
        </div>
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

/** The drawing. The money line itself (.ln) and the brush are moved by the parent, frame by frame. */
function Chart({ g, step, guess, amount, late, o, shown, bad }: { g: Geometry; step: Step; guess: number; amount: number; late: number; o: Outcome; shown: boolean; bad: boolean }) {
  const { w, h, X, Y, lim, sw, f, ax, phone } = g, y = Y(LIMIT - guess), paid = DUE + late, x = X(paid), end = X(31)
  return (
    <>
      <defs><clipPath id="over"><rect width={w} height={lim} /></clipPath><clipPath id="seen"><rect id="brush" height={h} /></clipPath></defs>
      <g className="ticks">{Array.from({ length: 21 }, (_, i) => <path key={i} d={`M${X(11 + i)} ${ax - f * 2.1}v${[14, BUY, 27].includes(11 + i) ? 10 : 5}`} />)}</g>
      <g className="names"><text x={X(14)} y={ax} textAnchor="middle">{phone ? '14 Jan' : 'Today, 14 Jan'}</text><text x={X(BUY)} y={ax} textAnchor={phone ? 'start' : 'middle'} dx={phone ? -10 : undefined}>{phone ? '18 Jan' : 'Mon 18 Jan'}</text></g>
      <path className="drop" d={`M${X(BUY)} ${lim}V${ax - f * 2.1}`} />
      <path className="limit" d={`M${X(11)} ${lim}H${end}`} /><text className="limit-name" x={phone ? end : X(11)} textAnchor={phone ? 'end' : 'start'} y={lim - f * 0.7}>Bank limit {inr(LIMIT)}</text>
      <g clipPath="url(#seen)">
        <path id="plan" className="plan" d={path(g, used(0, 0).slice(3), 14)} /><text className="plan-name" x={X(phone ? (step === 'told' ? 19.4 : 18.1) : 20.6)} y={Y(3_814_550) + f * 1.75}>{phone ? 'If on time' : 'If paid on time'}</text>
        <path className="ln" fill="none" strokeWidth={sw} strokeLinejoin="round" />
        <g id="hot" clipPath="url(#over)"><path className="area" /><path className="ln" fill="none" strokeWidth={sw} strokeLinejoin="round" /></g>
      </g>
      <path id="hunch" d={step === 'guess' ? `M${X(14)} ${Y(USED_TODAY)}L${X(BUY)} ${y}` : ''} />
      <circle className="now" cx={X(14)} cy={Y(USED_TODAY)} r={sw * 1.9} />
      <circle id="ring" cx={X(BUY)} cy={y} r={sw * 2.4} style={{ display: step === 'told' ? undefined : 'none' }} />
      {step === 'told' && <text className="yours" x={X(BUY) - sw * 4.4} y={y + f * .35} textAnchor="end">Your guess</text>}
      <text id="peak" x={X(BUY)} y={Y(LIMIT + Math.max(o.over, 0)) - sw * 4} fontSize={f * (phone ? 1.35 : 1.75)} textAnchor={phone ? 'middle' : 'start'}>{bad ? room(-o.over) : ''}</text>
      <g id="paid" style={{ display: shown && late ? undefined : 'none' }}>
        <circle cx={x} cy={Y(used(amount, late)[paid - 11])} r={sw * 1.7} />
        <text x={paid > 28 ? end : x} y={ax} textAnchor={paid > 28 ? 'end' : 'middle'}>{paid >= (phone ? 23 : 21) ? `Paid ${paid} Jan` : ''}</text>
      </g>
    </>
  )
}
