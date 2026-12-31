import { useTranslation } from 'react-i18next'
import { errorText } from '../lib/api'
import { dayMonth, longDate, rupees, shortDate } from '../lib/format'
import { useAnswers } from '../lib/queries'
import type { Answer, AnswersData, HoldAnswer } from '../lib/types'
import { ErrorNote, Section, Skeleton, Status } from './ui'

export type Way = 'cash' | 'chase' | 'hold'
export const WAYS: Way[] = ['chase', 'cash', 'hold']

/** The three ways out next to each other, each with the one line that says what to do. Everything here comes from forecast runs on the server; this only words it. */
export function Answers({ way = null, onWay }: { way?: Way | null; onWay?: (way: Way) => void }) {
  const { t } = useTranslation()
  const answers = useAnswers()
  if (answers.isLoading) return <Skeleton h={220} />
  if (answers.isError || !answers.data) return <ErrorNote text={errorText(answers.error)} retry={() => answers.refetch()} />
  const d = answers.data
  if (d.state === 'CLEAR') return null
  return (
    <Section title={t('v.side')}>
      {d.none_enough && <p className="lead">{t('answers.noneEnough')}</p>}
      <ul className="side">
        {WAYS.map((key) => {
          const a = d.answers[key]
          const { line, why, notes } = wording(a, d, t)
          return (
            <li key={key} className={way === key ? 'on' : ''}>
              <strong className="side-name">{t(`answers.${key}`)}</strong>
              <div><p className="side-line">{line}{why && ` ${why}`}</p>{notes.map((n) => <p key={n} className="muted">{n}</p>)}</div>
              <div className="side-end"><Status tone={a.enough ? 'in' : 'attn'}>{a.enough ? (a.later_break ? t('r.enoughTo', { date: shortDate(a.later_break.date) }) : t('answers.enough')) : t('answers.notEnough')}</Status>{a.lowest && a.enough && <span>{t('v.spare', { room: rupees(a.lowest.room_paise) })}</span>}{a.still_over && <span>{verdict(a, t)}</span>}</div>
              {onWay && a.series && <button className="btn btn-secondary" disabled={way === key} onClick={() => onWay(key)}>{way === key ? t('v.showing') : t('v.show')}</button>}
            </li>
          )
        })}
      </ul>
      <p className="small muted">{t('answers.checked', { date: longDate(d.checked_until) })}</p>
    </Section>
  )
}

type T = ReturnType<typeof useTranslation>['t']

/** What the forecast says after this change, in one or two sentences. */
export function verdict(a: Answer, t: T): string {
  const parts: string[] = []
  if (a.still_over) parts.push(t('answers.stillOver', { over: rupees(a.still_over.over_paise), date: longDate(a.still_over.date) }))
  else if (a.lowest) parts.push(a.lowest.room_paise === 0 ? t('answers.exactly', { date: longDate(a.lowest.date) }) : t('answers.lowest', { room: rupees(a.lowest.room_paise), date: longDate(a.lowest.date) }))
  if (a.enough && a.later_break) parts.push(t('answers.later', { date: longDate(a.later_break.date), over: rupees(a.later_break.over_paise) }))
  return parts.join(' ')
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
