import { useState } from 'react'
import factory from '../data/factory.json'
import { BUY, LIMIT, LOT, inr } from '../lib/model.ts'

/** The columns of a sheet a factory might keep, and the fields Ripple needs. `to` is the row on the right it belongs to. */
const MINE = [{ name: 'Party', row: 'Buyer A', to: 1 }, { name: 'Inv no', row: 'INV-0231', to: 0 }, { name: 'Bal.', row: '1,45,000', to: 3 }, { name: 'Due', row: '15-01-27', to: 2 }]
const RIPPLE = ['Bill number', 'Who owes you', 'Due date', 'Amount owed']
const ASK = 2, ROW = 64, GAP = 10, W = 120, mid = (i: number) => i * (ROW + GAP) + ROW / 2
const wire = (a: number, b: number) => `M0 ${mid(a)}C${W * .5} ${mid(a)} ${W * .5} ${mid(b)} ${W} ${mid(b)}`

export default function Records() {
  const [pick, setPick] = useState(''), done = pick === 'owed', high = MINE.length * (ROW + GAP) - GAP
  return (
    <section className="records" id="records" aria-labelledby="h7">
      <div className="wrap">
        <div className="say">
          <h2 id="h7">Bring your records as they are.</h2>
          <p>A sheet from Excel or a Tally export. Ripple finds what each column means and asks you about the one it does not know. Nothing is saved until you say so.</p>
          <ul className="kinds"><li><b>Works on sample files</b> Tally export, Excel sheet</li><li><b>Being built</b> PDF bills, other billing software</li></ul>
        </div>
        <div className="match">
          <p className="count" aria-live="polite"><b>{done ? 4 : 3} of 4</b> columns matched {!done && <span>1 needs you</span>}</p>
          <div className="heads"><span>Your sheet</span><span>What Ripple reads</span></div>
          <div className="pair">
            <ul className="mine">{MINE.map((m, i) => <li key={m.name} className={i === ASK && !done ? 'ask' : ''}><b>{m.name}</b><span>{m.row}</span></li>)}</ul>
            <svg viewBox={`0 0 ${W} ${high}`} preserveAspectRatio="none" aria-hidden="true">{MINE.map((m, i) => (i !== ASK || done) && <path key={m.name} pathLength={1} className={i === ASK ? 'new' : ''} d={wire(i, m.to)} />)}</svg>
            <ul className="theirs">{RIPPLE.map((r, i) => <li key={r} className={i === MINE[ASK].to && !done ? 'open' : ''}>{r}</li>)}</ul>
          </div>
          <div className={`fix${done ? ' ok' : ''}`}>
            <label htmlFor="bal">What is “Bal.” in your sheet?</label>
            <select id="bal" value={pick} onChange={(e) => setPick(e.target.value)}><option value="">Choose</option><option value="owed">Amount owed</option><option value="paid">Amount already paid</option><option value="skip">Leave this column out</option></select>
            <p aria-live="polite">{done ? 'Matched. Next you see every row before you save it.' : pick === 'paid' ? 'Then no column says how much is still owed. Every bill needs that.' : pick === 'skip' ? 'Without it Ripple cannot work out your cash. Every bill needs an amount.' : 'Pick one, and the line joins.'}</p>
          </div>
        </div>
        <p className="reads-head" id="reads-head">From a Tally export Ripple reads three reports. You add the rest.</p>
        <table className="reads" aria-labelledby="reads-head">
          <thead className="sr"><tr><th scope="col">Report</th><th scope="col">Sample row</th><th scope="col">Amount</th></tr></thead>
          <tbody>
            {factory.reports.map((r) => <tr key={r.name}><th scope="row">{r.tells}<small>{r.name}</small></th><td>{r.row.replace(' kg', '\u00a0kg')}<small>{r.day ? `Due ${r.day} January` : 'In stock today'}</small></td><td className="n">{inr(r.amount)}</td></tr>)}
            <tr className="you"><th scope="row">You add the rest<small>Not in these reports</small></th><td>Bank limit<small>Round bar to buy on {BUY} January</small></td><td className="n">{inr(LIMIT)}<small>{inr(LOT)}</small></td></tr>
          </tbody>
          <tfoot><tr><td colSpan={3}>Sample figures</td></tr></tfoot>
        </table>
      </div>
    </section>
  )
}
