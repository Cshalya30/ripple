import { useQuery, keepPreviousData } from '@tanstack/react-query'
import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Link } from 'react-router-dom'
import { api, errorText } from '../lib/api'
import { compact, longMonth, rupees, shortDate, shortMonth } from '../lib/format'
import { useBank } from '../lib/queries'
import { ErrorNote, Skeleton } from './ui'

type Guess = 'growth_pct' | 'buyer_days' | 'stock_days' | 'supplier_days'
interface Month { month: string; sales_paise: number; stock_paise: number; debtors_paise: number; suppliers_paise: number; bank_paise: number; over_paise: number | null }
interface Plan {
  status: 'READY' | 'NO_SALES'
  now: { bills: number; sales_month_paise: number; stock_paise: number; debtors_paise: number; suppliers_paise: number; used_paise: number; limit_paise: number | null; stock_days: number; buyer_days: number; supplier_days: number }
  guess: Record<Guess, number>; months: Month[]; most: { month: string; bank_paise: number }; first_over: string | null; more_paise: number | null; cover_now: number | null; cover_then: number | null
}
const START = { growth_pct: 20 } // a first guess, shown as one: the owner moves it
const SLIDERS: { key: Guess; label: 'p.gSales' | 'p.gBuyers' | 'p.gStock' | 'p.gSuppliers'; min: number; max: number }[] = [
  { key: 'growth_pct', label: 'p.gSales', min: -20, max: 60 }, { key: 'buyer_days', label: 'p.gBuyers', min: 15, max: 150 }, { key: 'stock_days', label: 'p.gStock', min: 5, max: 120 }, { key: 'supplier_days', label: 'p.gSuppliers', min: 0, max: 90 },
]

/** Ready to ask the bank. Its own 12-month sum: it shares the records with the daily forecast and nothing else. Every figure is the server's. */
export function AskBank() {
  const { t } = useTranslation()
  const [guess, setGuess] = useState<Partial<Record<Guess, number>>>(START)
  const [table, setTable] = useState(false)
  const query = new URLSearchParams(Object.entries(guess).map(([k, v]) => [k, String(v)])).toString()
  const plan = useQuery({ queryKey: ['bank-ask', query], queryFn: () => api.get<Plan>(`/bank/ask?${query}`), placeholderData: keepPreviousData })
  const short = useBank().data?.forecast?.first_day_over
  if (plan.isError) return <ErrorNote text={errorText(plan.error)} retry={() => plan.refetch()} />
  if (!plan.data) return <Skeleton h={420} />
  const d = plan.data
  if (d.status === 'NO_SALES') return <div className="empty-start"><p className="lead">{t('p.askNone')}</p><Link className="btn btn-primary" to="/app/import">{t('p.bring')}</Link></div>
  const limit = d.now.limit_paise
  const say = limit !== null && d.first_over
    ? <><b>{t('p.askOver', { limit: rupees(limit), month: longMonth(d.first_over) })}</b> {t('p.askMore', { amount: rupees(d.more_paise!), month: longMonth(d.most.month) })}</>
    : <>{limit !== null && <b>{t('p.askFits', { limit: rupees(limit) })} </b>}{t('p.askMost', { amount: rupees(d.most.bank_paise), month: longMonth(d.most.month) })}</>
  return (
    <div className="ask-bank">
      <h2 className="answer">{t('p.askHead')}</h2>
      <p className="lead">{say}</p>
      {short && <p className="muted ask-apart">{t('r.askApart', { date: shortDate(short.date) })}</p>}
      <div className="ask-bank-body">
        <form className="guesses" onSubmit={(e) => e.preventDefault()}>
          {SLIDERS.map(({ key, label, min, max }) => {
            const value = guess[key] ?? d.guess[key]
            const unit = (n: number) => (key === 'growth_pct' ? `${n}%` : t('common.days', { count: n }))
            return (
              <label key={key} className="guess">
                <span className="guess-name">{t(label)}</span><output>{unit(value)}</output>
                <input type="range" min={Math.min(min, d.now[key as 'buyer_days'] ?? min)} max={Math.max(max, d.now[key as 'buyer_days'] ?? max)} value={value} aria-label={t(label)} aria-valuetext={unit(value)}
                  onChange={(e) => setGuess({ ...guess, [key]: Number(e.target.value) })} />
                <small>{key === 'growth_pct' ? t('p.nowDays', { days: rupees(d.now.sales_month_paise) }) : t('p.nowDays', { days: unit(d.now[key as 'buyer_days']) })}</small>
              </label>
            )
          })}
          <button type="button" className="btn btn-quiet" onClick={() => setGuess({ growth_pct: 0 })}>{t('p.reset')}</button>
        </form>
        <div className="year">
          <div className="year-head"><span>{t('p.bankMoney')}</span><button className="btn btn-sm btn-quiet" onClick={() => setTable(!table)}>{t(table ? 'p.asChart' : 'p.asTable')}</button></div>
          {table ? (
            <div className="table-wrap"><table className="table">
              <thead><tr><th>{t('p.month')}</th><th className="money">{t('p.sales')}</th><th className="money">{t('p.bankMoney')}</th><th className="money">{t('p.overLimit')}</th></tr></thead>
              <tbody>{d.months.map((m) => <tr key={m.month}><td>{longMonth(m.month)}</td><td className="money">{rupees(m.sales_paise)}</td><td className="money">{rupees(m.bank_paise)}</td><td className="money amt-out">{m.over_paise ? rupees(m.over_paise) : ''}</td></tr>)}</tbody>
            </table></div>
          ) : <Bars months={d.months} limit={limit} label={`${t('p.bankMoney')}. ${t('p.askMost', { amount: rupees(d.most.bank_paise), month: longMonth(d.most.month) })}`} />}
        </div>
      </div>
      <dl className="facts">
        <div><dt>{t('p.kSales')} <small>{t('p.kSalesWhy', { count: d.now.bills })}</small></dt><dd>{rupees(d.now.sales_month_paise)}</dd></div>
        <div><dt>{t('p.kStock')}</dt><dd>{rupees(d.now.stock_paise)}</dd></div>
        <div><dt>{t('p.owedYou')}</dt><dd>{rupees(d.now.debtors_paise)}</dd></div>
        <div><dt>{t('p.youOwe')}</dt><dd>{rupees(d.now.suppliers_paise)}</dd></div>
        {d.cover_now !== null && <div><dt>{t('p.kCover')} <small>{t('p.kThen', { then: `₹${d.cover_then}` })}</small></dt><dd>₹{d.cover_now}</dd></div>}
      </dl>
      <div className="row-wrap"><a className="btn btn-primary" href={`/api/bank/ask/file.pdf?${query}`} download="ready-to-ask-the-bank.pdf">{t('p.pack')}</a><span className="muted small" style={{ maxWidth: '46ch' }}>{t('p.askWhy')} {t('p.askNote')}</span></div>
    </div>
  )
}

/** Twelve columns against the limit. Only what is above the dashed line is red. */
function Bars({ months, limit, label }: { months: Month[]; limit: number | null; label: string }) {
  const { t } = useTranslation()
  const [at, setAt] = useState<number | null>(null)
  const top = Math.max(limit ?? 0, ...months.map((m) => m.bank_paise), 1) * 1.1
  const share = (v: number) => `${(v / top) * 100}%`
  const shown = at === null ? null : months[at]
  return (
    <div className="bars" role="img" aria-label={label} onPointerLeave={() => setAt(null)}>
      <div className="bars-plot">
        {months.map((m, i) => {
          const inside = limit === null ? m.bank_paise : Math.min(limit, m.bank_paise)
          return <div key={m.month} className={`bar${at === i ? ' on' : ''}`} onPointerEnter={() => setAt(i)} onPointerDown={() => setAt(i)}>
            <i style={{ height: share(inside) }} />{!!m.over_paise && <i className="over" style={{ bottom: share(limit!), height: share(m.over_paise) }} />}
            <span>{compact(m.bank_paise)}</span>
          </div>
        })}
        {limit !== null && <div className="bars-limit" style={{ bottom: share(limit) }}><b>{t('bank.limitLine', { limit: rupees(limit) })}</b></div>}
        {shown && <div className="chart-tip" style={at! > 6 ? { left: 8, top: 8 } : { right: 8, top: 8 }}><b>{longMonth(shown.month)}</b><span>{t('p.bankMoney')} {rupees(shown.bank_paise)}</span>{!!shown.over_paise && <strong className="bad">{t('bank.over', { over: rupees(shown.over_paise) })}</strong>}</div>}
      </div>
      <div className="bars-names">{months.map((m) => <span key={m.month}>{shortMonth(m.month)}</span>)}</div>
    </div>
  )
}
