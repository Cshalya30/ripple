import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useNavigate } from 'react-router-dom'
import { api, errorText } from '../lib/api'
import { dayMonth, longDate, rupees, shortDate } from '../lib/format'
import { useAnswers, useMe, useWrite } from '../lib/queries'
import { useUI } from '../lib/store'
import type { Answer, AnswersData, CashAnswer, ChaseAnswer, HoldAnswer, SeriesPoint } from '../lib/types'
import { LimitChart } from './LimitChart'
import { ConfirmButton, ErrorNote, Skeleton } from './ui'

type Way = 'cash' | 'chase' | 'hold'

/** The one-line answer, and the three ways out. Everything here comes from forecast runs on the server; this only words it. */
export function Answers() {
  const { t } = useTranslation()
  const answers = useAnswers()
  const [way, setWay] = useState<Way | null>(null)
  if (answers.isLoading) return <><Skeleton h={64} w="80%" /><Skeleton h={300} style={{ marginTop: 20 }} /></>
  if (answers.isError || !answers.data) return <ErrorNote text={errorText(answers.error)} retry={() => answers.refetch()} />
  const d = answers.data
  if (d.state === 'CLEAR') {
    return (
      <div className="answers">
        <h1 className="answer good">{t(d.has_bank ? 'answers.clear' : 'answers.clearCash', { date: longDate(d.checked_until) })}</h1>
        <p className="answer-sub">{t('answers.clearLow', { date: longDate(d.lowest.date), room: rupees(d.lowest.room_paise) })}</p>
      </div>
    )
  }
  const over = { date: longDate(d.over.date), over: rupees(d.over.over_paise) }
  const headline = t(`answers.${d.has_bank ? 'overLimit' : 'short'}${d.over.day === 0 ? 'Today' : ''}` as 'answers.overLimit', over)
  const chosen = way ? d.answers[way] : null
  return (
    <div className="answers">
      <h1 className="answer bad">{headline}</h1>
      <p className="answer-sub">{d.none_enough ? t('answers.noneEnough') : t('answers.pick')}</p>
      <div className="ways">
        {(['cash', 'chase', 'hold'] as const).map((key) => (
          <Choice key={key} name={t(`answers.${key}`)} answer={d.answers[key]} data={d} open={way === key} onPick={() => setWay(way === key ? null : key)} />
        ))}
      </div>
      {d.has_bank && (
        <div className="ways-chart">
          <LimitChart days={points(chosen?.series ?? d.nothing.series, d)} ghost={chosen?.series ? points(d.nothing.series, d) : undefined} height={230}
            label={chosen ? verdict(chosen, t) : headline} />
          <p className="small muted" role="status">{chosen ? verdict(chosen, t) : t('answers.nothing')}</p>
        </div>
      )}
      <p className="small muted">{t('answers.checked', { date: longDate(d.checked_until) })}</p>
    </div>
  )
}

const points = (series: Answer['series'], d: AnswersData): SeriesPoint[] =>
  (series ?? []).map((p) => ({ day: p.day, date: p.date, room_paise: p.room_paise, used_paise: p.used_paise ?? undefined, limit_paise: d.usable_limit_paise ?? 0, cash_paise: 0, unpaid_dues_paise: 0, net_paise: p.room_paise }))

type T = ReturnType<typeof useTranslation>['t']

function verdict(a: Answer, t: T): string {
  const parts: string[] = []
  if (a.still_over) parts.push(t('answers.stillOver', { over: rupees(a.still_over.over_paise), date: longDate(a.still_over.date) }))
  else if (a.lowest) parts.push(a.lowest.room_paise === 0 ? t('answers.exactly', { date: longDate(a.lowest.date) }) : t('answers.lowest', { room: rupees(a.lowest.room_paise), date: longDate(a.lowest.date) }))
  if (a.enough && a.later_break) parts.push(t('answers.later', { date: longDate(a.later_break.date), over: rupees(a.later_break.over_paise) }))
  return parts.join(' ')
}

function Choice({ name, answer, data, open, onPick }: { name: string; answer: Answer; data: AnswersData; open: boolean; onPick: () => void }) {
  const { t } = useTranslation()
  const { figure, line, why, notes } = wording(answer, data, t)
  const late = answer.kind === 'CHASE' && data.state === 'OVER' ? data.overdue.filter((o) => !o.enough) : []
  const possible = !!answer.series
  return (
    <section className={`way${open ? ' open' : ''}${answer.enough ? '' : ' weak'}`}>
      <button className="way-pick" aria-expanded={open} onClick={onPick} disabled={!possible}>
        <span className="way-name">{name}</span>
        {figure && <span className="way-figure" aria-hidden="true">{figure}</span>}
        <span className="way-line">{line}{why && <span className="way-why"> {why}</span>}</span>
        <span className={`way-mark${answer.enough ? '' : ' no'}`}>{answer.enough ? t('answers.enough') : t('answers.notEnough')}</span>
      </button>
      {open && (
        <div className="way-more">
          {notes.map((n) => <p key={n}>{n}</p>)}
          <p>{verdict(answer, t)}</p>
          {late.length > 0 && <p className="way-late"><b>{t('answers.overdueAlone')}:</b> {late.map((o) => `${o.party_name}, ${rupees(o.amount_paise)}`).join('; ')}.</p>}
          <Act answer={answer} />
        </div>
      )}
    </section>
  )
}

function goods(p: NonNullable<HoldAnswer['purchase']>, t: T): string {
  if (!p.what) return t('answers.goods', { number: p.number })
  return /^[A-Z][a-z]/.test(p.what) ? p.what[0].toLowerCase() + p.what.slice(1) : p.what
}

function wording(a: Answer, data: AnswersData, t: T): { figure?: string; line: string; why?: string; notes: string[] } {
  const by = longDate(data.state === 'OVER' ? data.over.date : null)
  if (a.kind === 'CASH') {
    return { figure: rupees(a.amount_paise), line: t('answers.cashDo', { amount: rupees(a.amount_paise), date: longDate(a.by) }), notes: [a.give_back ? t('answers.cashBack', { date: longDate(a.give_back) }) : t('answers.cashNoBack', { days: data.check_days })] }
  }
  if (a.kind === 'CHASE') {
    if (!a.bills.length) return { line: t('answers.chaseNone', { date: by }), notes: [] }
    const one = a.bills.length === 1
    return {
      figure: rupees(a.amount_paise),
      line: one ? t('answers.chaseDo', { amount: rupees(a.amount_paise), party: a.bills[0].party_name, date: longDate(a.by) }) : t('answers.chaseMany', { amount: rupees(a.amount_paise), count: a.bills.length, date: longDate(a.by) }),
      notes: a.bills.map((b) => (one ? '' : `${b.party_name}, ${rupees(b.amount_paise)}. `) + (b.not_due_yet ? t('answers.chaseEarly', { bill: b.invoice_number, date: longDate(b.due_date) })
        : b.days_late ? t('answers.chaseLate', { bill: b.invoice_number, date: longDate(b.due_date), days: b.days_late }) : t('answers.chaseDue', { bill: b.invoice_number, date: longDate(b.due_date) }))),
    }
  }
  if (!a.purchase) return { line: t('answers.holdNone', { date: by }), notes: [] }
  const p = a.purchase
  return {
    figure: shortDate(p.to),
    why: p.money_in.map((m) => t('answers.moneyIn', { amount: rupees(m.amount_paise), date: dayMonth(m.date) })).join(' ') || undefined,
    line: t(p.moves === 'PAYMENT' ? 'answers.holdDo' : 'answers.holdDelivery', { what: goods(p, t), date: longDate(p.to), from: longDate(p.from) }),
    notes: p.orders.length ? p.orders.map((o) => (o.days === null ? t('answers.holdStuck', { order: o.order_id }) : t(o.days === 1 ? 'answers.holdSlipOne' : 'answers.holdSlip', { order: o.order_id, days: o.days }))) : [t('answers.holdNoSlip')],
  }
}

/** The next step for each answer. Ripple drafts or records it; a person decides. */
function Act({ answer }: { answer: CashAnswer | ChaseAnswer | HoldAnswer }) {
  const { t } = useTranslation()
  const ui = useUI()
  const navigate = useNavigate()
  const me = useMe().data
  const move = useWrite(({ id, to }: { id: string; to: string }) => api.post(`/purchase-orders/${encodeURIComponent(id)}/move`, { to }))
  if (!me) return null
  if (answer.kind === 'CASH') return <button className="btn btn-secondary" onClick={() => navigate('/app/book#fixes')}>{t('answers.askWay')}</button>
  if (answer.kind === 'CHASE') {
    return <div className="row-wrap">{answer.bills.map((b) => (
      <button key={b.event_id} className="btn btn-primary" onClick={() => ui.openComposer({ partyId: b.party_id, intent: 'reminder', invoiceId: b.invoice_id, payBy: answer.by })}>{t('answers.writeTo', { party: b.party_name })}</button>
    ))}</div>
  }
  const p = answer.purchase!
  return (
    <>
      <ConfirmButton className="btn btn-secondary" disabled={move.isPending} label={t('answers.move', { date: longDate(p.to) })} confirmLabel={t('answers.moveSure')}
        onConfirm={() => move.mutate({ id: p.record_id, to: p.to }, { onSuccess: () => ui.toast(t('answers.moved', { number: p.number, date: longDate(p.to) })) })} />
      {move.isError && <ErrorNote text={errorText(move.error)} />}
    </>
  )
}
