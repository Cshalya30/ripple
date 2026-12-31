import { useState, type CSSProperties } from 'react'
import { HABIT, LIMIT, YEAR, inr, year, type Guess } from '../lib/model.ts'

const SLIDERS: { k: keyof Guess; name: string; min: number; max: number; unit: string }[] = [
  { k: 'growth', name: 'Sales grow over the year', min: 0, max: 60, unit: '%' }, { k: 'buyers', name: 'Buyers pay after, on average', min: 30, max: 120, unit: ' days' }, { k: 'stock', name: 'Stock stays with you for', min: 20, max: 90, unit: ' days' },
]
const START: Guess = { growth: 20, buyers: HABIT.buyers, stock: HABIT.stock }
const lakh = (n: number) => `${(n / 100_000).toFixed(1)} L`

export default function Bank() {
  const [g, set] = useState(START), [at, setAt] = useState(-1), y = year(g), top = Math.max(LIMIT * 1.32, y.most.bank * 1.06), share = (v: number) => `${(v / top) * 100}%`
  const head = y.over ? `You will need more than your limit in ${y.over.name} ${y.over.year}.` : 'Your present limit is enough for the year.'
  const why = y.over ? `The most is ${inr(y.most.bank)} in ${y.most.name} ${y.most.year}: ${inr(y.more)} more than your limit today.` : `The most you need is ${inr(y.most.bank)}, in ${y.most.name} ${y.most.year}.`
  const m = at < 0 ? null : y.months[at], same = SLIDERS.every(({ k }) => g[k] === START[k])
  return (
    <section className={`bank${y.over ? ' over' : ''}`} id="bank" aria-labelledby="h4">
      <div className="wrap">
        <div className="say">
          <h2 id="h4">Ready to ask the bank.</h2>
          <p>A separate plan for the next 12 months, the way a bank reads them. Move your guesses, see when the limit gets tight, and take the pages with you. The daily forecast counts only what is already in your records. This plan adds the sales you expect.</p>
        </div>
        <div className="sheet">
          <div className="year">
            <p className="big" id="verdict" aria-live="polite">{head}</p><p id="why">{why}</p>
            <div className="bars" role="img" aria-label={`Bank money needed each month, from ${y.months[0].name} ${y.months[0].year} to ${y.months[11].name} ${y.months[11].year}. ${why}`} onPointerLeave={() => setAt(-1)}>
              <div className="cols" data-draw="" suppressHydrationWarning>
                {y.months.map((x, i) => <div key={x.name} className={at === i ? 'on' : ''} onPointerEnter={() => setAt(i)} onPointerDown={() => setAt(i)}><i style={{ height: share(Math.min(LIMIT, x.bank)) }} />{x.bank > LIMIT && <i className="hot" style={{ height: share(x.bank - LIMIT), bottom: share(LIMIT) }} />}<b>{(i === 0 || i === 11 || at === i) && lakh(x.bank)}</b></div>)}
                <p className="lim" style={{ bottom: share(LIMIT) }}><span>Limit {inr(LIMIT)}</span></p>
              </div>
              <div className="when">{y.months.map((x, i) => <span key={x.name} className={i % 2 ? 'odd' : ''}>{x.name.slice(0, 3)}</span>)}</div>
            </div>
            <p className="under">{m ? `${m.name} ${m.year}: ${inr(m.bank)}${m.bank > LIMIT ? `, ${inr(m.bank - LIMIT)} over the limit` : ''}` : 'Bank money needed month by month, in lakhs of rupees. A single short day, like 18 January, is in the daily forecast.'}</p>
          </div>
          <form className="guesses" onSubmit={(e) => e.preventDefault()}>
            {SLIDERS.map(({ k, name, min, max, unit }) => <label key={k}><span>{name}</span><output>{g[k]}{unit}</output><input type="range" id={`g_${k}`} min={min} max={max} value={g[k]} aria-valuetext={`${g[k]}${unit}`} style={{ '--f': `${((g[k] - min) / (max - min)) * 100}%` } as CSSProperties} onChange={(e) => set({ ...g, [k]: +e.target.value })} /></label>)}
            <p>Starts from {YEAR.bills} sample bills in 90 days: sales of {inr(YEAR.sales)} a month. {same ? 'Growth of 20% is only a first guess. ' : <button type="button" className="link" onClick={() => set(START)}>Reset</button>}</p>
            <p>Your own money in the business stays the same in this plan, so the bank’s part grows faster than sales.</p>
          </form>
          <a className="btn pack" href="/ripple-sample-bank-pack.pdf" download>Download a sample bank pack</a>
          <p className="fine">Sample figures. A plan to discuss, not a promise that a bank will agree. The bank decides.</p>
        </div>
      </div>
    </section>
  )
}
