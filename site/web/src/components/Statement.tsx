import { useState } from 'react'
import { LIMIT, USED_TODAY, inr, statement, verdict, type Figures } from '../lib/model.ts'
import { joinLink } from '../config.ts'
import Picture from './Picture.tsx'
import Stamp from './Stamp.tsx'
import Thread from './Thread.tsx'

const FULL = 6_000_000 // the bar's full width
const ROWS: { k: keyof Figures; name: string; note: string }[] = [
  { k: 'stock', name: 'Stock', note: '25% margin' },
  { k: 'cred', name: 'Unpaid suppliers', note: 'Taken off stock first' },
  { k: 'debt', name: 'Debtors', note: 'Under 90 days, 40% margin' },
  { k: 'age', name: 'Age of statement', note: 'Months since it was made' },
]

export default function Statement() {
  const [f, setF] = useState<Figures>({ stock: 2_800_000, cred: 800_000, debt: 4_500_000, age: 0 })
  const s = statement(f), { head, why } = verdict(f), join = joinLink('ca')
  const shown = (k: keyof Figures) => (k !== 'age' ? inr(f[k]) : f.age ? `${f.age} month${f.age > 1 ? 's' : ''}` : 'New')
  const counts: Partial<Record<keyof Figures, string>> = { stock: inr(s.stock), debt: inr(s.debt) }
  const Step = ({ k, name, by }: { k: keyof Figures; name: string; by: 1 | -1 }) => {
    const end = by < 0 ? f[k] <= 0 : f[k] >= (k === 'age' ? 6 : 8_000_000)
    return <button className={by > 0 ? 'up' : undefined} data-k={k} data-d={by} aria-label={`${by > 0 ? 'More' : 'Less'}: ${name}`} aria-disabled={end}
      onClick={() => { if (!end) setF((o) => ({ ...o, [k]: o[k] + by * (k === 'age' ? 1 : 100_000) })) }} />
  }
  return (
    <section className={`ca${s.bad ? ' bad' : ''}`} id="ca" aria-labelledby="h4">
      <i className="edge" aria-hidden="true" />
      <div className="say">
        <h2 id="h4" data-brush="">For CAs: the stock statement, drafted.</h2>
        <p>Ripple drafts it from your client’s Tally export, with the drawing power worked out. You check it, correct it and send it. It works on sample data, not yet proven with a real factory.</p>
        <p>Owners will use Ripple free. CA firms will pay per client. The price is not set yet.</p>
        {join && <a className="btn" data-join="ca" href={join} target="_blank" rel="noopener">Join the pilot</a>}
      </div>
      <div className="pic">
        <Picture wide="c" phone="cp" />
        <Thread h={900} th={1060} wide="M1428 0V24H655V608H734" tall="M382 0V350H7V869H28" />
        <div className="form">
          <h3>Stock statement</h3><Stamp /><p className="of">Sample client and sample bank terms. Change any figure.</p>
          <table>
            <thead><tr><th scope="col">January 2027</th><th scope="col"><span className="sr">Amount</span></th><th scope="col">Counts for</th></tr></thead>
            <tbody>
              {ROWS.map(({ k, name, note }) => (
                <tr key={k}>
                  <th scope="row">{name}<small>{note}</small></th>
                  <td><span className="num">{Step({ k, name, by: -1 })}<output id={`n_${k}`}>{shown(k)}</output>{Step({ k, name, by: 1 })}</span></td>
                  <td id={`c_${k}`}>{counts[k]}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="sum"><span>Drawing power</span><output id="dp">{inr(s.power)}</output></p>
          <div className="gauge" aria-hidden="true">
            <i id="dpbar" style={{ transform: `scaleX(${Math.min(1, s.power / FULL)})` }} />
            <em data-fill="" style={{ width: `${(USED_TODAY / FULL) * 100}%` }} />
            <span className="us" style={{ left: `${(USED_TODAY / FULL) * 100}%` }}><b>{`Used ${inr(USED_TODAY)}`}</b></span>
            <span className="li" style={{ left: `${(LIMIT / FULL) * 100}%` }}><b>Limit ₹40,00,000</b></span>
          </div>
          <div aria-live="polite"><p className="say2" id="verdict">{head}</p><p className="why" id="why">{why}</p></div>
        </div>
      </div>
    </section>
  )
}
