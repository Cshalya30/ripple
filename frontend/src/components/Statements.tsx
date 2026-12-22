import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { api, errorText } from '../lib/api'
import { longMonth, rupees, shortDate } from '../lib/format'
import { useStatement, useStatements, useWrite } from '../lib/queries'
import { useUI } from '../lib/store'
import type { Statement } from '../lib/types'
import { parseMoney, parsePercentToBps, parseWhole } from '../lib/validate'
import { ConfirmButton, ErrorNote, Section, Skeleton, Status } from './ui'

const FIGURES = ['stock_paise', 'unpaid_suppliers_paise', 'debtors_paise', 'debtors_old_paise'] as const
const plain = (paise: number) => rupees(paise).replace('₹', '')

/** The monthly stock statement. `client` is set on a CA's desk; an owner always sees their own. All sums are the server's. */
export function Statements({ client }: { client?: string }) {
  const { t } = useTranslation()
  const list = useStatements(client)
  const [picked, setPicked] = useState<string | null>(null)
  const start = useWrite((period: string) => api.post<Statement>(`/statements${q(client)}`, { period }))
  if (list.isLoading) return <Skeleton h={300} />
  if (list.isError || !list.data) return <ErrorNote text={errorText(list.error)} retry={() => list.refetch()} />
  const { statements, can_start } = list.data
  const period = picked ?? statements[0]?.period ?? null
  return (
    <Section title={t('st.title')}>
      <div className="months" role="group" aria-label={t('st.months')}>
        {statements.map((s) => (
          <button key={s.period} className="month" aria-pressed={s.period === period} onClick={() => setPicked(s.period)}>
            <strong>{longMonth(s.period)}</strong><span>{t(s.status === 'FINAL' ? 'st.final' : 'st.draft')}</span>
          </button>
        ))}
      </div>
      {can_start.length > 0 && (
        <p className="row-wrap">{can_start.slice(0, 2).map((m) => (
          <button key={m} className="btn btn-secondary" disabled={start.isPending} onClick={() => start.mutate(m, { onSuccess: () => setPicked(m) })}>{t('st.start', { month: longMonth(m) })}</button>
        ))}</p>
      )}
      {start.isError && <ErrorNote text={errorText(start.error)} />}
      {period ? <One key={period} period={period} client={client} /> : <p>{t('st.none')}</p>}
    </Section>
  )
}

const q = (client?: string) => (client ? `?client=${encodeURIComponent(client)}` : '')

function One({ period, client }: { period: string; client?: string }) {
  const statement = useStatement(period, client)
  if (statement.isError) return <ErrorNote text={errorText(statement.error)} retry={() => statement.refetch()} />
  if (!statement.data) return <Skeleton h={300} />
  return <Sheet key={JSON.stringify(statement.data)} s={statement.data} client={client} />
}

function Sheet({ s, client }: { s: Statement; client?: string }) {
  const { t } = useTranslation()
  const ui = useUI()
  const path = `/statements/${s.period}`
  const start = { stock_paise: plain(s.stock_paise), unpaid_suppliers_paise: plain(s.unpaid_suppliers_paise), debtors_paise: plain(s.debtors_paise), debtors_old_paise: plain(s.debtors_old_paise),
    stock_margin_bps: String(s.stock_margin_bps / 100), debtor_margin_bps: String(s.debtor_margin_bps / 100), debtor_age_days: String(s.debtor_age_days), note: s.note ?? '' }
  type Key = keyof typeof start
  const [v, setV] = useState(start)
  const save = useWrite((body: object) => api.put(path + q(client), body))
  const step = useWrite((name: string) => api.post(`${path}/${name}${q(client)}`))
  const final = s.status === 'FINAL'
  const dirty = (Object.keys(start) as Key[]).filter((k) => v[k] !== start[k])
  const checked = Object.fromEntries((Object.keys(start) as Key[]).filter((k) => k !== 'note').map((k) => [k,
    k.endsWith('_paise') ? parseMoney(v[k], { label: t(`st.${k}`), allowZero: true }) : k.endsWith('_bps') ? parsePercentToBps(v[k], t(`st.${k}`)) : parseWhole(v[k], 1, 365, t(`st.${k}`))])) as Record<string, { ok: true; value: number } | { ok: false; error: string }>
  const ok = Object.values(checked).every((c) => c.ok)
  const work = save.isPending || step.isPending
  const field = (k: Key) => {
    const c = checked[k]
    const byHand = (FIGURES as readonly string[]).includes(k) && s.changed.includes(k as typeof FIGURES[number])
    return (
      <label className="field">
        <span className="field-label">{t(`st.${k}`)}</span>
        <input className="input" inputMode="decimal" autoComplete="off" value={v[k]} disabled={final} aria-invalid={!c.ok} onChange={(e) => setV({ ...v, [k]: e.target.value })} />
        {!c.ok ? <span className="error-text">{c.error}</span> : byHand && s.books && <span className="field-hint">{t('st.byHand', { amount: rupees(s.books[k as typeof FIGURES[number]]) })}</span>}
      </label>
    )
  }
  const file = (kind: string) => `/api${path}/file.${kind}${q(client)}`
  return (
    <div className="sheet">
      <p className="sheet-mark"><Status tone={final ? 'in' : 'attn'}>{t(final ? 'st.isFinal' : 'st.isDraft')}</Status> {t('st.asOf', { date: shortDate(s.as_of) })}</p>
      <p className={`answer${s.above_power_paise ? ' bad' : ''}`}>{t('st.power', { amount: rupees(s.drawing_power_paise) })}</p>
      {!!s.above_power_paise && <p className="notice bad"><Status tone="out">{t('st.above', { amount: rupees(s.above_power_paise) })}</Status></p>}
      {s.unvalued_items.length > 0 && <p className="notice attn"><Status tone="attn">{t('st.unvalued', { items: s.unvalued_items.join(', ') })}</Status></p>}
      <form className="stack" style={{ gap: 18 }} noValidate onSubmit={(e) => {
        e.preventDefault()
        if (!ok || !dirty.length) return
        save.mutate(Object.fromEntries(dirty.map((k) => [k, k === 'note' ? v.note : (checked[k] as { value: number }).value])), { onSuccess: () => ui.toast(t('st.saved')) })
      }}>
        <div className="sheet-sum">
          <div className="form-grid">{field('stock_paise')}{field('unpaid_suppliers_paise')}{field('stock_margin_bps')}</div>
          <p>{t('st.fromStock', { amount: rupees(s.from_stock_paise) })}</p>
          <div className="form-grid">{field('debtors_paise')}{field('debtors_old_paise')}{field('debtor_age_days')}{field('debtor_margin_bps')}</div>
          <p>{t('st.fromDebtors', { amount: rupees(s.from_debtors_paise) })}</p>
        </div>
        <label className="field"><span className="field-label">{t('st.note')}</span><textarea className="input" rows={2} maxLength={1000} value={v.note} disabled={final} onChange={(e) => setV({ ...v, note: e.target.value })} /></label>
        {(save.isError || step.isError) && <ErrorNote text={errorText(save.error ?? step.error)} />}
        {!final && <div className="row-wrap">
          <button className="btn btn-primary" disabled={!dirty.length || !ok || work}>{t('st.save')}</button>
          <ConfirmButton className="btn btn-quiet" disabled={work} label={t('st.reread')} confirmLabel={t('st.rereadSure')} onConfirm={() => step.mutate('reread')} />
        </div>}
      </form>
      <dl className="facts">
        <div><dt>{t('st.powerName')}</dt><dd>{rupees(s.drawing_power_paise)}</dd></div>
        {s.limit_paise !== null && <>
          <div><dt>{t('bank.sanctioned')}</dt><dd>{rupees(s.limit_paise)}</dd></div>
          <div><dt>{t('bank.usable')} <small>{t('bank.usableWhy')}</small></dt><dd>{rupees(s.usable_limit_paise)}</dd></div>
          <div><dt>{t('bank.used')}</dt><dd>{rupees(s.used_paise)}</dd></div>
          <div><dt>{t(s.room_paise! < 0 ? 'st.over' : 'bank.room')}</dt><dd className={s.room_paise! < 0 ? 'bad' : ''}>{rupees(Math.abs(s.room_paise!))}</dd></div>
        </>}
        {s.before && <div><dt>{t('st.before', { month: longMonth(s.before.period) })}</dt><dd>{rupees(s.before.drawing_power_paise)}</dd></div>}
      </dl>
      <div className="row-wrap">
        <a className={`btn btn-secondary${dirty.length ? ' off' : ''}`} aria-disabled={dirty.length > 0} onClick={(e) => { if (dirty.length) { e.preventDefault(); ui.toast(t('st.saveFirst')) } }} href={file('xlsx')} download>{t('st.excel')}</a>
        <a className={`btn btn-secondary${dirty.length ? ' off' : ''}`} aria-disabled={dirty.length > 0} onClick={(e) => { if (dirty.length) { e.preventDefault(); ui.toast(t('st.saveFirst')) } }} href={file('pdf')} download>{t('st.pdf')}</a>
        {final ? <ConfirmButton className="btn btn-quiet" disabled={work} label={t('st.reopen')} confirmLabel={t('st.reopenSure')} onConfirm={() => step.mutate('reopen')} />
          : <ConfirmButton className="btn btn-quiet" disabled={work || dirty.length > 0} label={t('st.finish')} confirmLabel={t('st.finishSure')} onConfirm={() => step.mutate('final')} />}
      </div>
      <p className="small muted">{t('st.filesSay')} {t('st.finalWhy')}</p>
      <Lines s={s} />
    </div>
  )
}

function Lines({ s }: { s: Statement }) {
  const { t } = useTranslation()
  const bills = (['suppliers', 'debtors', 'debtors_old'] as const).filter((k) => s.lines[k].length)
  return (
    <div className="lines">
      {s.lines.stock.length > 0 && (
        <details><summary>{t('st.linesStock', { count: s.lines.stock.length })}</summary>
          <div className="table-wrap"><table className="table"><tbody>{s.lines.stock.map((x) => (
            <tr key={x.name}><td>{x.name}</td><td className="money">{(x.qty / (x.unit_factor || 1)).toLocaleString('en-IN')} {x.unit}</td><td className="money">{rupees(x.value_paise)}</td></tr>
          ))}</tbody></table></div></details>
      )}
      {bills.map((k) => (
        <details key={k}><summary>{t(`st.lines_${k}`, { count: s.lines[k].length })}</summary>
          <div className="table-wrap"><table className="table">
            <tbody>{s.lines[k].map((x) => (
              <tr key={x.number + x.name}><td>{x.name}</td><td>{x.number}</td><td>{t('st.days', { count: x.age_days })}</td><td className="money">{rupees(x.amount_paise)}</td></tr>
            ))}</tbody></table></div></details>
      ))}
    </div>
  )
}
