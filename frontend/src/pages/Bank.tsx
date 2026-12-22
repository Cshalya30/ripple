import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Link } from 'react-router-dom'
import { LimitChart } from '../components/LimitChart'
import { Statements } from '../components/Statements'
import { ConfirmButton, Dialog, ErrorNote, Section, Seg, Skeleton, Status } from '../components/ui'
import { api, errorText } from '../lib/api'
import { dayDate, longDate, rupees, shortDate } from '../lib/format'
import { useBank, useCaAccess, useWrite } from '../lib/queries'
import { useUI } from '../lib/store'
import type { BankAccount, BankData, Me } from '../lib/types'
import { parseMoney, parsePercentToBps, parseWhole } from '../lib/validate'

const plain = (paise: number) => rupees(paise).replace('₹', '')

export default function Bank({ me }: { me: Me }) {
  const { t } = useTranslation()
  const bank = useBank()
  const [editing, setEditing] = useState(false)
  if (bank.isLoading) return <div className="page"><Skeleton h={30} w={260} /><Skeleton h={260} style={{ marginTop: 24 }} /></div>
  if (bank.isError || !bank.data) return <div className="page"><ErrorNote text={errorText(bank.error)} retry={() => bank.refetch()} /></div>
  const d = bank.data
  return (
    <div className="page">
      <h1 className="page-title">{t('bank.title')}</h1>
      {d.account ? <Limit data={d} account={d.account} onEdit={() => setEditing(true)} /> : (
        <div className="empty-start">
          <p className="lead">{t('bank.addWhy')}</p>
          <button className="btn btn-primary" onClick={() => setEditing(true)}>{t('bank.add')}</button>
        </div>
      )}
      <Statements />
      <p><Link className="btn btn-secondary" to="/app/import">{t('tally.open')}</Link></p>
      {me.user.role === 'OWNER' && <YourCa />}
      {editing && <BankForm data={d} onClose={() => setEditing(false)} />}
    </div>
  )
}

/** Who outside the business may open the statements. */
function YourCa() {
  const { t } = useTranslation()
  const toast = useUI((s) => s.toast)
  const access = useCaAccess(true)
  const [email, setEmail] = useState('')
  const add = useWrite((body: object) => api.post('/ca/access', body))
  const remove = useWrite((id: string) => api.del(`/ca/access/${encodeURIComponent(id)}`))
  return (
    <Section title={t('ca.yours')}>
      <p style={{ maxWidth: '62ch' }}>{t('ca.yoursWhy')}</p>
      {access.data?.cas.map((c) => (
        <p key={c.id} className="row-wrap"><span><b>{c.name}</b> {c.email}</span>
          <ConfirmButton label={t('ca.remove')} confirmLabel={t('ca.removeSure')} disabled={remove.isPending} onConfirm={() => remove.mutate(c.id)} /></p>
      ))}
      <form className="row-wrap" style={{ alignItems: 'flex-end' }} onSubmit={(e) => { e.preventDefault(); add.mutate({ email: email.trim() }, { onSuccess: () => { setEmail(''); toast(t('ca.added')) } }) }}>
        <label className="field" style={{ flex: '1 1 240px', maxWidth: 360 }}><span className="field-label">{t('ca.email')}</span><input className="input" type="email" autoComplete="off" required value={email} onChange={(e) => setEmail(e.target.value)} /></label>
        <button className="btn btn-secondary" disabled={add.isPending}>{t('ca.add')}</button>
      </form>
      {(add.isError || remove.isError || access.isError) && <ErrorNote text={errorText(add.error ?? remove.error ?? access.error)} />}
    </Section>
  )
}

function Limit({ data, account: a, onEdit }: { data: BankData; account: BankAccount; onEdit: () => void }) {
  const { t } = useTranslation()
  const [table, setTable] = useState(false)
  const [onTime, setOnTime] = useState(false)
  const f = data.forecast
  const length = Math.max(30, Math.min(data.days.length, (f?.first_day_over?.day ?? 0) + 10))
  const punctual = data.days_on_time?.slice(0, length)
  const picked = pickDays(data, onTime)
  const days = picked.days.slice(0, length)
  const heading = t(picked.heading)
  const answer = f?.first_day_over
    ? t('bank.breaks', { date: dayDate(f.first_day_over.date), over: rupees(f.first_day_over.over_paise) })
    : t('bank.holds', { days: data.days.length })
  const interest = days.reduce((sum, d) => sum + (d.interest_paise ?? 0), 0)
  return (
    <>
      <p className={`answer${f?.first_day_over || a.room_paise < 0 ? ' bad' : ''}`}>{answer}</p>
      <Meter account={a} />
      {a.warnings.map((w) => (
        <p key={w} className={`notice ${w.startsWith('USED') || w === 'STATEMENT_TOO_OLD' ? 'bad' : 'attn'}`}>
          <Status tone={w.startsWith('USED') || w === 'STATEMENT_TOO_OLD' ? 'out' : 'attn'}>{t(`bank.warn_${w}`, { date: dayDate(a.statement.too_old_from) })}</Status>
        </p>
      ))}
      <dl className="facts">
        <div><dt>{t('bank.sanctioned')}</dt><dd>{rupees(a.sanctioned_limit_paise)}</dd></div>
        <div><dt>{t('bank.power')} <small>{a.statement.as_of && a.drawing_power_paise !== null ? t('bank.powerFrom', { date: shortDate(a.statement.as_of) }) : t('bank.powerNone')}</small></dt><dd>{rupees(a.drawing_power_paise)}</dd></div>
        <div><dt>{t('bank.usable')} <small>{t('bank.usableWhy')}</small></dt><dd>{rupees(a.usable_limit_paise)}</dd></div>
        <div><dt>{t('bank.used')}</dt><dd>{rupees(a.used_paise)}</dd></div>
        <div><dt>{t('bank.room')}</dt><dd className={a.room_paise < 0 ? 'bad' : ''}>{rupees(a.room_paise)}</dd></div>
        <div><dt>{t('bank.rate')}</dt><dd>{t('bank.perYear', { rate: a.annual_rate_bps / 100 })}</dd></div>
      </dl>
      <button className="btn btn-secondary" onClick={onEdit}>{t('bank.change')}</button>
      <Section title={heading} aside={<button className="btn btn-sm btn-quiet" onClick={() => setTable(!table)}>{table ? t('bank.showChart') : t('bank.showDays')}</button>}>
        {punctual && (
          <div className="chart-pick">
            <Seg label={heading} value={onTime ? 'time' : 'usual'} onChange={(v) => setOnTime(v === 'time')}
              options={[{ value: 'usual', label: t('bank.payUsual') }, { value: 'time', label: t('bank.payOnTime') }]} />
          </div>
        )}
        {table ? (
          <div className="table-wrap">
            <table className="table">
              <thead><tr><th>{t('bank.day')}</th><th className="money">{t('bank.usedCol')}</th><th className="money">{t('bank.room')}</th></tr></thead>
              <tbody>{days.map((d) => (
                <tr key={d.day}><td>{dayDate(d.date)}</td><td className="money">{rupees(d.used_paise)}</td>
                  <td className={`money${d.room_paise! < 0 ? ' amt-out' : ''}`}>{d.room_paise! < 0 ? t('bank.over', { over: rupees(-d.room_paise!) }) : rupees(d.room_paise)}</td></tr>
              ))}</tbody>
            </table>
          </div>
        ) : <LimitChart days={days} label={`${heading}. ${t('bank.chartAria', { limit: rupees(a.usable_limit_paise), days: days.length, answer: onTime && punctual ? promise(punctual, t) : answer })}`} />}
        {punctual && <p>{promise(punctual, t)}</p>}
        {interest > 0 && <p className="small muted">{t('bank.interestNote', { amount: rupees(interest) })}</p>}
      </Section>
    </>
  )
}

/** The heading and the line come from the same run, together, so one can never describe the other's data. */
export function pickDays(data: Pick<BankData, 'days' | 'days_on_time'>, onTime: boolean) {
  if (!data.days_on_time) return { heading: 'bank.daily' as const, days: data.days }
  return onTime ? { heading: 'bank.daily' as const, days: data.days_on_time } : { heading: 'bank.dailyUsual' as const, days: data.days }
}

/** What the same days look like if every bill is paid on its due date. */
function promise(days: BankData['days'], t: ReturnType<typeof useTranslation>['t']): string {
  const first = days.find((d) => d.room_paise! < 0)
  if (first) return t('bank.onTimeBreaks', { date: longDate(first.date), over: rupees(-first.room_paise!) })
  const low = days.reduce((a, b) => (b.room_paise! < a.room_paise! ? b : a))
  return t('bank.onTimeHolds', { date: longDate(low.date), room: rupees(low.room_paise) })
}

/** How full the limit is right now. */
export function Meter({ account: a }: { account: BankAccount }) {
  const { t } = useTranslation()
  const over = a.room_paise < 0
  const share = a.usable_limit_paise > 0 ? Math.min(100, (a.used_paise / a.usable_limit_paise) * 100) : 100
  return (
    <div className="meter-block">
      <div className={`meter${over ? ' over' : ''}`} aria-hidden="true"><i style={{ width: `${share}%` }} /></div>
      <p>{over ? t('bank.overNow', { over: rupees(-a.room_paise) }) : t('bank.freeOf', { room: rupees(a.room_paise), limit: rupees(a.usable_limit_paise) })}</p>
    </div>
  )
}

function BankForm({ data, onClose }: { data: BankData; onClose: () => void }) {
  const { t } = useTranslation()
  const toast = useUI((s) => s.toast)
  const a = data.account
  const rules = a ?? data.defaults
  const [v, setV] = useState({
    label: a?.label ?? t('bank.cc'), kind: a?.kind ?? 'CC', limit: a ? plain(a.sanctioned_limit_paise) : '', used: a ? plain(a.used_paise) : '',
    rate: a ? String(a.annual_rate_bps / 100) : '', stock: String(rules.stock_margin_bps / 100), debtor: String(rules.debtor_margin_bps / 100),
    age: String(rules.debtor_age_days), months: String(rules.statement_max_age_months), power: a?.use_drawing_power ?? true,
  })
  const [errors, setErrors] = useState<Record<string, string>>({})
  const save = useWrite((body: object) => api.put('/bank', body))
  const set = (key: string) => (e: { target: { value: string } }) => { setV({ ...v, [key]: e.target.value }); setErrors({ ...errors, [key]: '' }) }

  const submit = (e: React.FormEvent) => {
    e.preventDefault()
    const checks = {
      limit: parseMoney(v.limit, { label: t('bank.sanctioned') }), used: parseMoney(v.used, { label: t('bank.used'), allowZero: true }),
      rate: parsePercentToBps(v.rate, t('bank.rate')), stock: parsePercentToBps(v.stock, t('bank.stockMargin')), debtor: parsePercentToBps(v.debtor, t('bank.debtorMargin')),
      age: parseWhole(v.age, 1, 365, t('bank.ageLimit')), months: parseWhole(v.months, 1, 12, t('bank.shelfLife')),
    }
    const bad = Object.fromEntries(Object.entries(checks).flatMap(([key, c]) => (c.ok ? [] : [[key, c.error]])))
    if (!v.label.trim()) bad.label = t('bank.name')
    setErrors(bad)
    if (Object.keys(bad).length) return
    const value = (key: keyof typeof checks) => (checks[key] as { value: number }).value
    save.mutate({
      label: v.label, kind: v.kind, sanctioned_limit_paise: value('limit'), annual_rate_bps: value('rate'), use_drawing_power: v.power,
      stock_margin_bps: value('stock'), debtor_margin_bps: value('debtor'), debtor_age_days: value('age'), statement_max_age_months: value('months'),
      // Only sent when it was changed: sending it again would reset the opening balance to the figure on screen.
      ...(a && v.used === plain(a.used_paise) ? {} : { used_today_paise: value('used') }),
    }, { onSuccess: () => { toast(t('bank.saved')); onClose() } })
  }
  const field = (key: 'limit' | 'used' | 'rate' | 'stock' | 'debtor' | 'age' | 'months', label: string, hint?: string) => (
    <label className="field">
      <span className="field-label">{label}</span>
      <input className="input" inputMode="decimal" autoComplete="off" value={v[key]} onChange={set(key)} aria-invalid={!!errors[key]} aria-describedby={errors[key] ? `bank-${key}-error` : undefined} />
      {errors[key] ? <span className="error-text" id={`bank-${key}-error`}>{errors[key]}</span> : hint && <span className="field-hint">{hint}</span>}
    </label>
  )
  return (
    <Dialog open onClose={onClose} title={a ? t('bank.change') : t('bank.add')} wide>
      <form onSubmit={submit} className="stack" style={{ gap: 18 }}>
        <div className="form-grid">
          <label className="field"><span className="field-label">{t('bank.name')}</span><input className="input" value={v.label} maxLength={80} onChange={set('label')} />{errors.label && <span className="error-text">{errors.label}</span>}</label>
          <label className="field"><span className="field-label">{t('bank.kind')}</span>
            <select className="select" value={v.kind} onChange={set('kind')}><option value="CC">{t('bank.cc')}</option><option value="OD">{t('bank.od')}</option></select></label>
        </div>
        <div className="form-grid">{field('limit', t('bank.sanctioned'))}{field('used', t('bank.used'), t('bank.usedHint'))}{field('rate', t('bank.ratePct'))}</div>
        <fieldset className="plain-set">
          <legend>{t('bank.bankRules')}</legend>
          <p className="field-hint">{t('bank.bankRulesWhy')}</p>
          <div className="form-grid">{field('stock', t('bank.stockMargin'))}{field('debtor', t('bank.debtorMargin'))}{field('age', t('bank.ageLimit'))}{field('months', t('bank.shelfLife'))}</div>
          <label className="check"><input type="checkbox" checked={v.power} onChange={(e) => setV({ ...v, power: e.target.checked })} /> {t('bank.usePower')}</label>
        </fieldset>
        {save.isError && <ErrorNote text={errorText(save.error)} />}
        <div className="dialog-actions"><button type="button" className="btn btn-secondary" onClick={onClose}>{t('common.cancel')}</button><button className="btn btn-primary" disabled={save.isPending}>{t('bank.save')}</button></div>
      </form>
    </Dialog>
  )
}
