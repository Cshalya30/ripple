import { useState } from 'react'
import { Trans, useTranslation } from 'react-i18next'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { GuardView } from '../guard/GuardView'
import { Flap, Flaps, Place } from '../components/Place'
import { PlaceLoading } from '../components/Outside'
import { useAnchor } from '../lib/anchor'
import { RunwayChart, RunwayTable } from '../components/RunwayChart'
import { Transactions } from '../components/Transactions'
import { Amount, ErrorNote, Section, Seg, Skeleton, SkeletonRows, Status } from '../components/ui'
import { api, errorText } from '../lib/api'
import { isFinance } from '../lib/roles'
import { onDay, dayDate, percent, rupees, shortDate } from '../lib/format'
import { useBook, useFixes, useRisk } from '../lib/queries'
import { useUI } from '../lib/store'
import type { ChanceAfter, DipItem, Evaluation, Me, Risk, RunPayload } from '../lib/types'

export function Book({ me }: { me: Me }) {
  const { t } = useTranslation()
  const book = useBook()
  const risk = useRisk()
  const [params, setParams] = useSearchParams()
  const tab = ['risk', 'ledger'].includes(params.get('tab') ?? '') ? params.get('tab')! : 'position'
  const [window, setWindow] = useState<30 | 60 | 90>(90)
  const [asTable, setAsTable] = useState(false)

  useAnchor(!!book.data && tab === 'position')

  if (book.isLoading) return <PlaceLoading />
  if (book.isError || !book.data) return <Place title={t('go.ahead')}><ErrorNote text={`${t('shell.engineUnreachable')} ${errorText(book.error)}`} retry={() => book.refetch()} /></Place>
  const { position: pos, series, summary, why, run } = book.data
  const low = summary.lowest
  const fan = risk.data?.status === 'READY' && risk.data.snapshot_hash === run.snapshot_hash ? risk.data.fan : undefined

  return (
    <Place title={t('go.ahead')} sub={t('p.ahead')}
      facts={[
        pos.bank_used_paise ? { k: t('bank.used'), n: rupees(pos.bank_used_paise) } : { k: t('p.cashNow'), n: rupees(pos.cash_now_paise) },
        ...(low ? [{ k: t('p.lowest'), n: rupees(low.net_paise, { sign: true }), m: dayDate(low.date), tone: low.net_paise < 0 ? 'bad' as const : undefined }] : []),
      ]}
      actions={<Link className="btn btn-secondary" to="/app/engine?view=flow">{t('f.days')}</Link>}
      flaps={<Flaps label={t('go.ahead')}>
        <Flap on={tab === 'position'} onClick={() => setParams({})}>{t(pos.bank_used_paise ? 'r.roomTabShort' : 'p.cashTab')}</Flap>
        <Flap on={tab === 'risk'} onClick={() => setParams({ tab: 'risk' })}>{t('f.risk')}</Flap>
        <Flap on={tab === 'ledger'} onClick={() => setParams({ tab: 'ledger' })}>{t('f.entries')}</Flap>
      </Flaps>} bare>

      {tab === 'risk' && <div className="leaf"><GuardView /></div>}
      {tab === 'ledger' && <div className="leaf"><Section title={t('book.transactions')}><Transactions /></Section></div>}
      {tab === 'position' && (
        <>
          <div className="ahead">
            <div className="leaf"><Section title={t(pos.bank_used_paise ? 'r.roomTab' : 'p.cashTab')} aside={
              <div className="row">
                <Seg label={t('bookPage.window')} value={String(window) as '30' | '60' | '90'} onChange={(v) => setWindow(Number(v) as 30 | 60 | 90)}
                  options={[{ value: '30', label: t('common.days', { count: 30 }) }, { value: '60', label: t('common.days', { count: 60 }) }, { value: '90', label: t('common.days', { count: 90 }) }]} />
                <button className="btn btn-sm btn-quiet" onClick={() => setAsTable(!asTable)} aria-pressed={asTable}>{asTable ? t('bookPage.viewChart') : t('bookPage.viewTable')}</button>
              </div>
            }>
              <p className="small muted" style={{ margin: '6px 0 10px' }}>
                {t(pos.bank_used_paise ? 'r.roomLine' : 'r.cashLine')} {summary.first_shortfall
                  ? <Trans i18nKey="bookPage.firstShortfall" values={{ amount: rupees(-summary.first_shortfall.shortfall_paise), date: dayDate(summary.first_shortfall.date) }} components={{ b: <strong className="amt-out" /> }} />
                  : <>{t('bookPage.noShortfall', { days: summary.horizon_days })}</>}
              </p>
              {asTable ? <RunwayTable series={series} fan={fan} window={window} /> : <RunwayChart series={series} fan={fan} buffer={summary.buffer_paise} window={window} />}
              <details className="how"><summary>{t('r.how')}</summary><p>
                <strong>{t('bookPage.netToday', { amount: rupees(pos.net_paise, { sign: true }) })}</strong>
                <span className="muted"> = cash {rupees(pos.cash_now_paise)} + to receive {rupees(pos.to_receive_paise)} − to pay {rupees(pos.to_pay_paise)}{pos.bank_used_paise ? <> − bank limit used {rupees(pos.bank_used_paise)}</> : null}.</span>
                {pos.pending_cheques.count ? <span className="muted"> {pos.pending_cheques.count} cheque pending, {rupees(pos.pending_cheques.value_paise)}.</span> : null}
                <span className="muted"> Materials on the way {rupees(pos.materials_on_the_way.value_paise)} ({pos.materials_on_the_way.count} {pos.materials_on_the_way.count === 1 ? 'lot' : 'lots'}). Goods to deliver {rupees(pos.goods_to_deliver.value_paise)} ({pos.goods_to_deliver.count} {pos.goods_to_deliver.count === 1 ? 'order' : 'orders'}).</span>
              </p></details>
            </Section></div>
            <div className="leaf"><Section title={t('book.risk')}>
              <RiskGlance risk={risk.data} isError={risk.isError} runHash={run.snapshot_hash} />
            </Section></div>
          </div>

          <div className="leaf"><Section title={t('book.why')}><Why items={why} /></Section></div>

          <div className="leaf"><Section title={t('book.fixes')} id="fixes"><Fixes me={me} /></Section></div>
        </>
      )}
    </Place>
  )
}

function RiskGlance({ risk, isError, runHash }: { risk?: Risk; isError: boolean; runHash: string }) {
  const { t } = useTranslation()
  if (isError || risk?.status === 'UNAVAILABLE') return <p className="muted">{t('bookPage.riskUnavailable')}</p>
  if (!risk || risk.status === 'COMPUTING' || risk.status === 'MISSING' || (risk.snapshot_hash && risk.snapshot_hash !== runHash)) {
    return <div className="stack"><p className="muted" style={{ margin: 0 }}>{t('bookPage.riskRecalculating')}</p><Skeleton h={18} w="60%" /><Skeleton h={18} w="40%" /></div>
  }
  if (risk.status === 'INSUFFICIENT_HISTORY') {
    return <p className="muted">{t('bookPage.riskInsufficient', { payments: risk.payments_used })}</p>
  }
  const chance = risk.shortfall_chance!
  return (
    <div>
      <Fifty chance={chance} />
      {risk.first_shortfall?.p50 && (
        <p className="small" style={{ margin: '12px 0' }}>
          Most likely first short day: <strong>{dayDate(risk.first_shortfall.p50.date)}</strong>
          {risk.first_shortfall.p10 && risk.first_shortfall.p90 && <span className="muted"> (range {shortDate(risk.first_shortfall.p10.date)} to {shortDate(risk.first_shortfall.p90.date)})</span>}
        </p>
      )}
      <p className="micro faint">From {risk.n_samples} possible futures, worked out from how late each buyer has paid before.</p>
      <Link className="btn btn-sm btn-secondary" to="/app/book?tab=risk">{t('bookPage.openRisk')}</Link>
    </div>
  )
}

/** The chance as 50 marks that can be counted, for 30, 60 or 90 days. */
function Fifty({ chance }: { chance: NonNullable<Risk['shortfall_chance']> }) {
  const { t } = useTranslation()
  const [days, setDays] = useState<'30' | '60' | '90'>('30')
  const bad = Math.round((chance[days] ?? 0) * 50)
  return (
    <div className="fifty">
      <p className="fifty-n">{percent(chance[days])}</p>
      <div className="fifty-dots" aria-hidden="true">{Array.from({ length: 50 }, (_, i) => <i key={i} className={i < bad ? 'on' : ''} style={{ transitionDelay: `${i * 6}ms` }} />)}</div>
      <p>{t('b.ofFifty', { n: bad, days })}</p>
      <Seg label={t('bookPage.chanceShortfall')} value={days} onChange={setDays} options={(['30', '60', '90'] as const).map((d) => ({ value: d, label: t('common.days', { count: Number(d) }) }))} />
    </div>
  )
}

function Why({ items }: { items: DipItem[] }) {
  const { t } = useTranslation()
  const ui = useUI()
  const navigate = useNavigate()
  if (!items.length) return <p className="muted">{t('bookPage.whyEmpty')}</p>
  return (
    <ol style={{ listStyle: 'none', padding: 0, margin: 0 }}>
      {items.map((item, i) => (
        <li key={item.event_id} className="list-row clickable" style={{ cursor: 'pointer' }}
          onClick={() => { ui.selectEvent(item.event_id); ui.setEngineView('flow'); navigate('/app/engine') }}>
          <span className="list-index">{i + 1}</span>
          <div className="grow">
            <div>{item.kind === 'BLOCKED_PAYMENT' ? `${item.label}, due ${onDay(item.day)}` : item.kind === 'LATE_RECEIPT' ? `${item.title} ${item.days_overdue ? 'is late' : 'usually pays late'}` : `${item.label}, paid ${onDay(item.day)}`}</div>
            <span className="sub">
              {item.kind === 'BLOCKED_PAYMENT' && <>cannot be paid on the due day, short {rupees(item.shortfall_paise ?? 0)}{item.executed_day !== null && item.executed_day !== undefined ? `; paid ${onDay(item.executed_day)}, ${item.lateness_days} days late` : '; not paid within the forecast'}</>}
              {item.kind === 'LATE_RECEIPT' && <>{item.days_overdue ? `${item.days_overdue} days overdue, ` : ''}expected {item.executed_day !== null && item.executed_day !== undefined ? `${onDay(item.executed_day)}` : 'after the forecast window'}</>}
              {item.kind === 'RECENT_OUTFLOW' && <>{item.days_before} days before the dip</>}
            </span>
          </div>
          {item.kind === 'LATE_RECEIPT' && item.invoice_id && (
            <button className="btn btn-sm btn-secondary" onClick={(e) => { e.stopPropagation(); ui.openVoiceCall(item.invoice_id!) }}>
              Call customer
            </button>
          )}
          <Amount paise={item.amount_paise} direction={item.kind === 'LATE_RECEIPT' ? 'IN' : 'OUT'} sign={item.kind === 'LATE_RECEIPT'} />
        </li>
      ))}
    </ol>
  )
}

function Fixes({ me }: { me: Me }) {
  const { t } = useTranslation()
  const fixes = useFixes()
  const ui = useUI()
  const navigate = useNavigate()
  const [selected, setSelected] = useState<string | null>(null)
  const [busy, setBusy] = useState<string | null>(null)
  if (fixes.isLoading) return <SkeletonRows rows={4} />
  if (fixes.isError || !fixes.data) return <ErrorNote text={errorText(fixes.error)} retry={() => fixes.refetch()} />
  if (!fixes.data.fixes.length) return <p className="muted">{t('bookPage.fixesEmpty')}</p>

  const tryInEngine = async (evaluation: Evaluation) => {
    setBusy(evaluation.fix.id)
    try {
      const res = await api.post<{ key: string; evaluation: Evaluation; run: RunPayload; chance_after?: ChanceAfter }>('/engine/scenario', { fix_id: evaluation.fix.id })
      ui.setPlaying(false)
      ui.setScenario({ key: res.key, label: evaluation.fix.title, evaluation: res.evaluation, run: res.run, chance: res.chance_after, request: { fix_id: evaluation.fix.id } })
      ui.setDiff(true)
      ui.setEngineView('flow')
      ui.setDay(res.evaluation.first_shortfall_after?.day ?? (fixes.data!.fixes[0]?.dip_after_day ?? 0))
      navigate('/app/engine')
    } catch (error) {
      ui.toast(errorText(error))
    } finally {
      setBusy(null)
    }
  }

  const chosen = fixes.data.fixes.find((f) => f.fix.id === selected)
  const base = fixes.data.baseline_risk
  const work = fixes.data.fixes.filter((f) => f.enough)
  const help = fixes.data.fixes.filter((f) => !f.enough)
  const table = (rows: Evaluation[]) => (
      <div className="table-wrap">
        <table className="table cards fixes">
          <thead>
            <tr>
              <th style={{ width: 28 }} />
              <th>{t('bookPage.colOption')}</th>
              <th className="money">{t('bookPage.colLowest')}</th>
              <th className="money">{t('bookPage.colChance')}<span className="sub">30d · 60d</span></th>
              <th className="money">{t('bookPage.colCost')}</th>
              <th>{t('bookPage.colShortfallAfter')}</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {rows.map((f) => (
              <tr key={f.fix.id} className={`clickable${selected === f.fix.id ? ' selected' : ''}`} onClick={() => setSelected(f.fix.id)}>
                <td className="c-hide"><input type="radio" name="fix" checked={selected === f.fix.id} onChange={() => setSelected(f.fix.id)} aria-label={f.fix.title} /></td>
                <td className="wrap c-main" style={{ minWidth: 220 }}>{f.fix.title}<span className="sub">{f.fix.summary}</span></td>
                <td className="money" data-l={t('bookPage.colLowest')}><span className={f.dip_after_paise !== null && f.dip_after_paise < 0 ? 'amt-out' : ''}>{rupees(f.dip_after_paise, { sign: true, hidePaise: true })}</span></td>
                <td className="money" data-l={t('bookPage.colChance')}>
                  {f.chance_after?.status === 'READY'
                    ? <span title={`${f.chance_after.n_samples} simulated futures`}>{percent(f.chance_after.shortfall_chance?.['30'])} · {percent(f.chance_after.shortfall_chance?.['60'])}</span>
                    : <span className="faint small">{f.chance_after?.status === 'INSUFFICIENT_HISTORY' ? 'no history' : 'calculating'}</span>}
                </td>
                <td className="money" data-l={t('bookPage.colCost')}>{f.fix.cost_paise ? <span>{rupees(-f.fix.cost_paise, { hidePaise: true })}</span> : <span className="faint">{t('bookPage.costNone')}</span>}<span className="sub">{f.fix.cost_paise ? f.fix.cost_label : ''}</span></td>
                <td data-l={t('bookPage.colShortfallAfter')}>{f.first_shortfall_after ? <Status tone="out">{onDay(f.first_shortfall_after.day)}</Status> : <Status tone="in">{t('bookPage.none')}</Status>}</td>
                <td className="right c-wide"><button className="btn btn-sm btn-secondary" disabled={busy !== null} onClick={(e) => { e.stopPropagation(); void tryInEngine(f) }}>{busy === f.fix.id ? t('bookPage.running') : t('bookPage.tryInEngine')}</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
  )
  return (
    <>
      {work.length ? <><h3 className="fix-head good">{t('answers.fixesWork')}</h3>{table(work)}</> : <p className="fix-head">{t('answers.fixesNone')}</p>}
      {help.length > 0 && <><h3 className="fix-head">{t('answers.fixesHelp')}</h3>{table(help)}</>}
      <details className="how"><summary>{t('r.how')}</summary><p>
        Enough means no day goes over up to {dayDate(fixes.data.fixes[0].checked_until)}. Lowest point after: the least cash on any day with the fix applied. Chance after: the simulated futures run again with the fix
        {base?.status === 'READY' ? ` (today, without a fix: ${percent(base.shortfall_chance['30'])} · ${percent(base.shortfall_chance['60'])})` : ''}. </p></details>
      {chosen && (
        <div className="notice row-wrap" style={{ marginTop: 12 }}>
          <span className="grow">
            <strong>{chosen.fix.title}.</strong> {chosen.changed_events.length} dates move. {chosen.snapshot_edits.length ? chosen.snapshot_edits.join(' ') : ''}
            {chosen.late_orders_after.length ? ` Late orders after: ${chosen.late_orders_after.map((o) => `${o.order_id} +${o.lateness_days}d`).join(', ')}.` : ' No late orders after.'}
          </span>
          {chosen.fix.message && isFinance(me.user.role) && (
            <button className="btn btn-primary" onClick={() => ui.openComposer({ partyId: chosen.fix.message!.party_id, intent: chosen.fix.message!.intent as any, fixId: chosen.fix.id, invoiceId: chosen.fix.message!.invoice_id })}>
              Draft the message
            </button>
          )}
        </div>
      )}
    </>
  )
}
