import { useState, type ReactNode } from 'react'
import { useTranslation } from 'react-i18next'
import { Link, useNavigate } from 'react-router-dom'
import { Answers, type Way } from '../components/Answers'
import { Glyph } from '../components/Glyph'
import { Morning } from '../components/Morning'
import { Place } from '../components/Place'
import { Amount, ErrorNote, Section, Skeleton, StripCell } from '../components/ui'
import { Board } from '../components/Board'
import type { GuardBrief } from '../guard/types'
import { api, errorText } from '../lib/api'
import { addDays, clock, dayDate, percent, rupees, shortDate, weekday } from '../lib/format'
import { useAnswers, useBank, useParty, usePurchaseOrders, useSalesOrders, useToday, useWrite, type TodayData } from '../lib/queries'
import { useUI } from '../lib/store'

/** The papers under the board: a wide column, a narrow one, then full-width strips. Move a name to move that part of the screen; take it out to hide it. */
const PAPERS: Record<'wide' | 'narrow' | 'full', (keyof typeof PAPER)[]> = { wide: ['do', 'ways'], narrow: ['week', 'message', 'risk'], full: ['strip', 'changes'] }

export function Today() {
  const { t } = useTranslation()
  const today = useToday()
  const answers = useAnswers()
  const [picked, setPicked] = useState<Way | null>(null)
  // The whole board appears at once: with only some of the figures here, its panels would stand half empty.
  const chased = answers.data?.state === 'OVER' ? answers.data.answers.chase.bills[0]?.party_id ?? null : null
  const waiting = [useBank(), useSalesOrders(), usePurchaseOrders(), useParty(chased)].some((q) => q.isLoading)

  if (today.isError || (!today.isLoading && !today.data)) {
    const empty = (today.error as any)?.status === 404
    return (
      <Place title={empty ? t('v.start') : t('v.cannotLoad')} sub={empty ? t('todayPage.setUp') : undefined} narrow
        actions={empty ? <><Link className="btn btn-primary" to="/app/import">{t('v.bringRecords')}</Link><Link className="btn btn-secondary" to="/setup">{t('todayPage.describe')}</Link></> : undefined} bare={empty}>
        {!empty && <ErrorNote text={`${t('shell.engineUnreachable')} ${errorText(today.error)}`} retry={() => today.refetch()} />}
      </Place>
    )
  }
  if (!today.data || answers.isLoading || waiting) return <StageLoading />
  const d = today.data
  // Nothing is picked at first: the board opens on the problem, and picking a way out changes the whole chain.
  const over = answers.data?.state === 'OVER'
  const slot: Slot = { d, over, way: over ? picked : null, onWay: (w) => { setPicked(w); document.querySelector('.stage-top')?.scrollIntoView({ behavior: 'smooth', block: 'end' }) }, t }
  if (!answers.data) return <Place title={t('v.cannotLoad')} narrow><ErrorNote text={errorText(answers.error)} retry={() => answers.refetch()} /></Place>
  return (
    <div className="today">
      <Board data={answers.data} way={slot.way} onWay={setPicked}>
        <div className="cols-paper wide-left"><Papers names={PAPERS.wide} slot={slot} /><Papers names={PAPERS.narrow} slot={slot} /></div>
        <Papers names={PAPERS.full} slot={slot} />
        <p className="papers-foot">{t('go.worked', { time: clock(d.run.created_at).slice(0, 5) })}</p>
      </Board>
    </div>
  )
}

function Papers({ names, slot }: { names: (keyof typeof PAPER)[]; slot: Slot }) {
  return <div className="papers-col">{names.map((name) => { const paper = PAPER[name](slot); return paper && <div key={name} id={name === 'ways' ? 'side' : name} className={`leaf paper-${name}`}>{paper}</div> })}</div>
}

interface Slot { d: TodayData; over: boolean; way: Way | null; onWay: (way: Way) => void; t: ReturnType<typeof useTranslation>['t'] }
const PAPER = {
  do: ({ d, t }: Slot) => <Section title={t('today.doToday')}><DoToday items={d.do_today} today={d.date} /></Section>,
  week: ({ d, t }: Slot) => <Section title={t('today.thisWeek')}><Week days={d.week} /></Section>,
  ways: ({ over, way, onWay }: Slot) => (over ? <Answers way={way} onWay={onWay} /> : null),
  message: () => <Morning />,
  strip: ({ d }: Slot) => <Strip d={d} />,
  // With a bank limit the board already says this; the rest is under Everything, What could go wrong.
  risk: ({ d }: Slot) => (d.guard ? <GuardStrip brief={d.guard} /> : null),
  changes: ({ d, t }: Slot) => (d.changes ? <Section title={t('today.changed')} aside={<span className="small muted">since {clock(d.changes.since)}</span>}><Changes changes={d.changes} /></Section> : null),
} satisfies Record<string, (slot: Slot) => ReactNode>

/** The same shapes as the finished board, so nothing jumps when the figures arrive. */
function StageLoading() {
  const { t } = useTranslation()
  return (
    <div className="today"><div className="board stage loading" role="status" aria-label={t('v.loading')}>
      <div className="say"><Skeleton h={54} w={360} /><Skeleton h={20} w={280} style={{ marginTop: 12 }} /></div>
      {['kel', 'bank', 'steel', 'order'].map((n) => <div key={n} className={`node ${n}`} style={{ minHeight: n === 'kel' ? 300 : undefined }}><div style={{ padding: n === 'bank' ? 20 : 0, width: '100%' }}><Skeleton h={18} w="55%" /><Skeleton h={26} w="80%" style={{ marginTop: 10 }} /></div></div>)}
      <div className="lamp" aria-hidden="true"><i className="cool" style={{ opacity: 1 }} /></div>
    </div></div>
  )
}

function Strip({ d }: { d: TodayData }) {
  const { t } = useTranslation()
  const bank = useBank().data
  const s = d.summary
  const account = bank?.account
  const over = bank?.forecast?.first_day_over
  return (
    <div className="strip">
      {account
        ? <StripCell label={t('go.roomLeft')}><span className={account.room_paise < 0 ? 'amt-out' : ''}>{rupees(account.room_paise)}</span></StripCell>
        : <StripCell label={t('common.cashNow')}>{rupees(d.position.cash_now_paise)}</StripCell>}
      <StripCell label={t('common.toReceive')} sub={t('common.customers', { count: d.position.customers_owing })}><span className="amt-in">{rupees(d.position.to_receive_paise)}</span></StripCell>
      <StripCell label={t('common.toPay')} sub={t('common.suppliers', { count: d.position.suppliers_owed })}>{rupees(d.position.to_pay_paise)}</StripCell>
      {account ? (
        <StripCell label={over ? t('go.overIn') : t('go.limitHolds')} sub={over ? t('go.overOn', { date: shortDate(over.date) }) : undefined}>
          {over ? t('common.days', { count: over.day }) : t('common.days', { count: bank!.days.length })}
        </StripCell>
      ) : <StripCell label={t('common.runway')} sub={s.buffer_breach ? t('common.bufferBreach', { date: shortDate(s.buffer_breach.date) }) : t('common.noShortfall', { days: s.horizon_days })}>
        {s.runway_days != null ? t('common.days', { count: s.runway_days }) : `${s.horizon_days}+ days`}
      </StripCell>}
    </div>
  )
}

function DoToday({ items, today }: { items: any[]; today: string }) {
  const { t } = useTranslation()
  const ui = useUI()
  const navigate = useNavigate()
  const receive = useWrite((poId: string) => api.patch(`/purchase-orders/${encodeURIComponent(poId)}`, { status: 'ARRIVED' }))
  if (!items.length) return <p className="muted">{t('today.nothing')}</p>
  return (
    <ol style={{ listStyle: 'none', padding: 0, margin: 0 }}>
      {items.map((a, i) => (
        <li className="list-row" key={i}>
          <span className="list-index">{i + 1}</span>
          <div className="grow">
            {a.kind === 'CHASE' && (
              <>
                <div className="row"><span className="grow">{t('today.chase', { party: a.party_name })}</span><Amount paise={a.amount_paise} direction="IN" sign={false} /></div>
                <span className="sub" style={{ color: 'var(--haldi)' }}>
                  {a.for_limit ? t('answers.needBy', { date: shortDate(a.due_date), by: shortDate(a.need_by) })
                    : a.enough === false ? `${t('answers.overdueAlone')} · ${t('today.overdue', { days: a.days_overdue })}`
                    : a.risk_share ? t('today.overdueRisk', { days: a.days_overdue, share: percent(a.risk_share) }) : t('today.overdue', { days: a.days_overdue })} · {a.invoice_number}
                </span>
              </>
            )}
            {a.kind === 'PAY' && (
              <>
                <div className="row"><span className="grow">{t('today.pay', { party: a.party_name })}</span><Amount paise={a.amount_paise} direction="OUT" sign={false} /></div>
                <span className="sub">{t('today.due', { date: dayDate(a.due_date) })} · {a.invoice_number}</span>
              </>
            )}
            {a.kind === 'RECEIVE' && (
              <>
                <div>{t('today.confirm', { party: a.party_name })}</div>
                <span className="sub">{a.po_number} expected today</span>
              </>
            )}
            {a.kind === 'STOCK' && (
              <>
                <div>{t('today.stock', { order: a.order_id })}</div>
                <span className="sub" style={{ color: 'var(--out)' }}>{t('go.waitsFor', { order: a.order_id, material: a.material_name, what: a.short_label, date: shortDate(addDays(today, a.to_day)) })}</span>
              </>
            )}
          </div>
          {a.kind === 'CHASE' && (
            <div className="row" style={{ gap: 6 }}>
              <button className="btn btn-secondary" onClick={() => ui.openComposer({ partyId: a.party_id, intent: 'reminder', invoiceId: a.invoice_id, payBy: a.need_by ?? undefined })}>{t('common.remind')}</button>
              <button className="btn btn-secondary" onClick={() => ui.openVoiceCall(a.invoice_id)}>{t('todayPage.callCustomer')}</button>
            </div>
          )}
          {a.kind === 'PAY' && <button className="btn btn-secondary" onClick={() => ui.openPayment({ partyId: a.party_id, invoiceId: a.invoice_id, amountPaise: a.amount_paise, direction: 'OUT' })}>{t('common.markPaid')}</button>}
          {a.kind === 'RECEIVE' && <button className="btn btn-secondary" disabled={receive.isPending} onClick={() => receive.mutate(a.po_id, { onSuccess: () => ui.toast('Goods received. Stock and forecast updated.') })}>{t('common.received')}</button>}
          {a.kind === 'STOCK' && <button className="btn btn-secondary" onClick={() => navigate('/app/inventory')}>{t('go.seeStock')}</button>}
        </li>
      ))}
    </ol>
  )
}

/** Payments that do not fit on their day. An order that waits for material is not one of them. */
const unpaid = (d: TodayData['week'][number]): any[] => d.blocked_items.filter((b: any) => b.amount_paise)

function Week({ days }: { days: TodayData['week'] }) {
  const { t } = useTranslation()
  const busy = days.filter((d) => d.in_paise || d.out_paise || unpaid(d).length)
  if (!busy.length) return <p className="muted">{t('go.quietWeek')}</p>
  return (
    <ul className="week">
      <li className="head" aria-hidden="true"><span /><span className="money">{t('common.in')}</span><span className="money">{t('common.out')}</span></li>
      {busy.map((d) => (
        <li key={d.day}>
          <span>{weekday(d.date)} {shortDate(d.date)}</span>
          <span className="money amt-in">{d.in_paise ? <><span className="sr-only">{t('common.in')} </span>{rupees(d.in_paise)}</> : ''}</span>
          <span className="money">{d.out_paise ? <><span className="sr-only">{t('common.out')} </span>{rupees(d.out_paise)}</> : ''}</span>
          {unpaid(d).map((b, i) => <span key={i} className="cannot">{t('go.cannotPay', { what: b.label, amount: rupees(b.amount_paise) })}</span>)}
        </li>
      ))}
    </ul>
  )
}

function Changes({ changes }: { changes: NonNullable<TodayData['changes']> }) {
  const { t: tr } = useTranslation()
  const runwayDelta = changes.runway_before !== null && changes.runway_after !== null ? changes.runway_after - changes.runway_before : null
  const runwayText = changes.runway_before === changes.runway_after ? tr('todayPage.runwayUnchanged')
    : changes.runway_after === null ? tr('todayPage.noShortfallAny')
      : runwayDelta !== null ? tr(runwayDelta > 0 ? 'todayPage.runwayUp' : 'todayPage.runwayDown', { days: Math.abs(runwayDelta) }) : tr('todayPage.runwayNow', { days: changes.runway_after })
  return (
    <div className="stack" style={{ gap: 4 }}>
      {changes.transactions.map((t, i) => (
        <p key={i} style={{ margin: 0 }}>
          <Glyph name={t.direction === 'IN' ? 'CASH_RECEIPT' : 'SUPPLIER_PAYMENT'} style={{ verticalAlign: '-3px', marginRight: 6 }} />
          {t.party_name ?? 'Expense'} {t.direction === 'IN' ? 'paid' : 'was paid'} <Amount paise={t.amount_paise} direction={t.direction as 'IN' | 'OUT'} sign={false} /> ({t.medium}{t.reference ? `, ref ${t.reference.slice(0, 4)}…` : ''}{t.status === 'PENDING' ? ', pending' : ''}).
        </p>
      ))}
      <p style={{ margin: 0 }} className="muted">{runwayText}{changes.lowest_before_paise !== null && changes.lowest_after_paise !== null && changes.lowest_before_paise !== changes.lowest_after_paise
        ? ` ${tr('todayPage.lowestPoint', { from: rupees(changes.lowest_before_paise), to: rupees(changes.lowest_after_paise) })}` : ''}</p>
    </div>
  )
}

/** One line from Risk and Finance; the detail lives in Book. */
function GuardStrip({ brief }: { brief: GuardBrief }) {
  const { t } = useTranslation()
  const word = t({ ok: 'todayPage.verdictOk', watch: 'todayPage.verdictWatch', act: 'todayPage.verdictAct' }[brief.verdict.level])
  return (
    <Link to="/app/book?tab=risk" className={`guard-strip-link level-${brief.verdict.level}`} aria-label={t('todayPage.openRiskAria')}>
      <span className="guard-light" aria-hidden="true" />
      <span className="grow">
        <strong>{t('todayPage.riskFinance', { word })}</strong>{' '}
        <span className="muted">{brief.verdict.reasons[0]}</span>
      </span>
      <span aria-hidden="true">›</span>
    </Link>
  )
}
