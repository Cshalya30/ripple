import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Link, useSearchParams } from 'react-router-dom'
import { DatasheetButton } from '../components/DatasheetButton'
import { Flap, Flaps, Place } from '../components/Place'
import { Transactions } from '../components/Transactions'
import { Amount, Dialog, ErrorNote, LastSix, SkeletonRows, Status } from '../components/ui'
import { api, errorText } from '../lib/api'
import { percent, rupees, shortDate } from '../lib/format'
import { useAnswers, useParties, useWrite } from '../lib/queries'
import { useUI } from '../lib/store'
import type { Me, PartyRow } from '../lib/types'
import { parseWhole } from '../lib/validate'

export function Khata({ me }: { me: Me }) {
  const { t } = useTranslation()
  const [params, setParams] = useSearchParams()
  const view = params.get('tab') === 'pay' ? 'pay' : params.get('tab') === 'entries' ? 'entries' : 'collect'
  const tab = view === 'pay' ? 'SUPPLIER' : 'CUSTOMER'
  const [adding, setAdding] = useState(false)
  const buyers = useParties('CUSTOMER')
  const suppliers = useParties('SUPPLIER')
  const parties = tab === 'CUSTOMER' ? buyers : suppliers
  const late = buyers.data?.parties.filter((p) => p.days_overdue > 0).length ?? 0
  const ui = useUI()

  return (
    <Place title={t('v.money')} sub={t('p.moneyWhy')}
      facts={[
        ...(buyers.data ? [{ k: t('p.owedYou'), n: rupees(buyers.data.total_outstanding_paise), m: late ? t('p.lateNow', { count: late }) : t('p.noneLate'), tone: late ? 'warn' as const : 'good' as const, onClick: () => setParams({}) }] : []),
        ...(suppliers.data ? [{ k: t('p.youOwe'), n: rupees(suppliers.data.total_outstanding_paise), m: t('p.names', { count: suppliers.data.parties.length }), onClick: () => setParams({ tab: 'pay' }) }] : []),
      ]}
      actions={<>
        <button className="btn btn-primary" onClick={() => ui.openPayment({})}>{t('common.recordPayment')}</button>
        {view !== 'entries' && <button className="btn btn-secondary" onClick={() => setAdding(true)}>{tab === 'CUSTOMER' ? t('khataPage.addCustomer') : t('khataPage.addSupplier')}</button>}
      </>}
      flaps={<Flaps label={t('v.money')}>
        <Flap on={view === 'collect'} onClick={() => setParams({})}>{t('money.collect')}</Flap>
        <Flap on={view === 'pay'} onClick={() => setParams({ tab: 'pay' })}>{t('money.pay')}</Flap>
        <Flap on={view === 'entries'} onClick={() => setParams({ tab: 'entries' })}>{t('money.entries')}</Flap>
      </Flaps>}>
      {view === 'entries' && <Transactions />}
      {view !== 'entries' && parties.isLoading && <SkeletonRows rows={8} h={48} />}
      {view !== 'entries' && parties.isError && <ErrorNote text={errorText(parties.error)} retry={() => parties.refetch()} />}
      {view !== 'entries' && parties.data && (parties.data.parties.length === 0
        ? <div className="empty-start"><p className="lead">{t(tab === 'CUSTOMER' ? 'money.noneCollect' : 'money.nonePay')}</p><Link className="btn btn-primary" to="/app/import">{t('tally.open')}</Link></div>
        : tab === 'CUSTOMER' ? <Customers rows={parties.data.parties} total={parties.data.total_outstanding_paise} msme={!!me.business.udyam_number} />
        : <Suppliers rows={parties.data.parties} total={parties.data.total_outstanding_paise} />)}
      <AddParty open={adding} kind={tab} onClose={() => setAdding(false)} />
    </Place>
  )
}

function Customers({ rows, total, msme }: { rows: PartyRow[]; total: number; msme: boolean }) {
  const ui = useUI()
  const { t } = useTranslation()
  const answers = useAnswers().data
  const first = answers?.state === 'OVER' ? answers.answers.chase.bills.map((b) => b.party_id) : []
  // Whoever's bill decides the short day comes first, then whoever is late, then the biggest.
  const rank = (p: PartyRow) => (first.includes(p.id) ? 0 : p.days_overdue > 0 ? 1 : 2)
  const sorted = [...rows].sort((a, b) => rank(a) - rank(b) || b.outstanding_paise - a.outstanding_paise)
  return (
    <div className="table-wrap">
      {total === 0 && <div className="notice row-wrap no-bills"><span className="grow">{t('r.noBills')}</span><Link className="btn btn-primary" to="/app/import">{t('p.bring')}</Link></div>}
      <table className="table tight cards">
        <thead>
          <tr>
            <th>#</th><th>{t('khataPage.customer')}</th><th className="hide-narrow">{t('khataPage.buys')}</th><th>{t('khataPage.terms')}</th><th className="money money-first">{t('khataPage.outstanding')}</th>
            <th>{t('khataPage.oldestDue')}</th><th className="hide-mobile">{t('khataPage.paysAvg')}</th><th className="hide-mobile">{t('khataPage.last6')}</th>{msme && <th className="hide-mobile">{t('khataPage.clock45')}</th>}<th />
          </tr>
        </thead>
        <tbody>
          {sorted.map((p, i) => (
            <tr key={p.id} className="clickable" onClick={() => ui.openParty(p.id)}>
              <td className="mono faint c-hide">{i + 1}</td>
              <td className="wrap c-main">{p.name}{first.includes(p.id) && <span className="sub first">{t('r.chaseFirst')}</span>}<span className="sub">{p.city}{p.risk_share ? ` · ${t('money.ofRisk', { share: percent(p.risk_share) })}` : ''}</span></td>
              <td className="small muted hide-narrow">{p.tags.slice(0, 3).join(', ')}</td>
              <td className="small nowrap" data-l={t('khataPage.terms')}>{t('common.days', { count: p.terms_days })}</td>
              <td className="money money-first c-amt"><Amount paise={p.outstanding_paise} direction="IN" sign={false} /></td>
              <td className="wrap small" data-l={t('khataPage.oldestDue')}>
                {p.oldest_due ? <span className="mono">{shortDate(p.oldest_due)}</span> : <span className="faint">·</span>}
                {p.days_overdue > 0 && <span className="sub" style={{ color: 'var(--out)' }}>{t('money.late', { days: p.days_overdue })}</span>}
              </td>
              <td className="small hide-mobile nowrap" title={p.n_payments ? `Pays ${p.avg_delay_days} days late on average over ${p.n_payments} payments` : 'No payment history'}>
                {p.n_payments ? (p.avg_delay_days! > 0 ? <span className="mono">{t('khataPage.daysLate', { days: p.avg_delay_days })}</span> : t('khataPage.onTime')) : <span className="faint">{t('khataPage.noHistory')}</span>}
              </td>
              <td className="hide-mobile"><LastSix delays={p.last6 ?? []} /></td>
              {msme && (
                <td className="small hide-mobile">
                  {p.msme_clock_days_left === undefined ? <span className="faint">·</span>
                    : p.msme_clock_days_left < 0 ? <Status tone="out">{t('khataPage.over45')}</Status>
                      : <Status tone={p.msme_clock_days_left <= 7 ? 'attn' : 'wait'}>{t('khataPage.daysLeft', { days: p.msme_clock_days_left })}</Status>}
                </td>
              )}
              <td className="right c-wide" onClick={(e) => e.stopPropagation()}><div className="row-actions">
                {p.outstanding_paise > 0 && <button className="btn btn-sm btn-secondary" onClick={() => ui.openComposer({ partyId: p.id, intent: 'reminder' })}>{t('common.remind')}</button>}{' '}
                <button className="btn btn-sm btn-quiet" onClick={() => ui.openPayment({ partyId: p.id, direction: 'IN' })}>{t('khataPage.record')}</button>{' '}
                <DatasheetButton compact className="btn btn-sm btn-quiet" label="Download customer datasheet (CSV)" target={{ kind: 'party', id: p.id, name: p.name }} />
              </div></td>
            </tr>
          ))}
        </tbody>
        <tfoot>
          <tr><td className="c-hide" /><td className="muted c-main">{t('khataPage.totalOutstanding')}</td><td className="hide-narrow" /><td className="c-hide" /><td className="money money-first c-amt"><span>{rupees(total)}</span></td><td className="c-hide" colSpan={msme ? 5 : 4} /></tr>
        </tfoot>
      </table>
    </div>
  )
}

function Suppliers({ rows, total }: { rows: PartyRow[]; total: number }) {
  const ui = useUI()
  const { t } = useTranslation()
  const terms = (p: PartyRow) => (p.terms_type === 'ADVANCE' ? t('khataPage.advance') : p.terms_type === 'ON_DELIVERY' ? t('khataPage.onDelivery') : t('khataPage.creditDays', { days: p.terms_days }))
  return (
    <div className="table-wrap">
      <table className="table tight cards">
        <thead>
          <tr><th>#</th><th>{t('khataPage.supplier')}</th><th className="hide-mobile">{t('khataPage.supplies')}</th><th>{t('khataPage.terms')}</th><th className="money money-first">{t('khataPage.youOwe')}</th><th>{t('khataPage.nextDue')}</th><th className="hide-mobile">{t('khataPage.leadTime')}</th><th className="hide-mobile">{t('khataPage.msmeStatus')}</th><th /></tr>
        </thead>
        <tbody>
          {rows.map((p, i) => (
            <tr key={p.id} className="clickable" onClick={() => ui.openParty(p.id)}>
              <td className="mono faint c-hide">{i + 1}</td>
              <td className="wrap c-main">{p.name}<span className="sub">{p.city}</span></td>
              <td className="small muted hide-mobile">{p.tags.slice(0, 3).join(', ')}</td>
              <td className="small" data-l={t('khataPage.terms')}>{terms(p)}</td>
              <td className="money money-first c-amt"><Amount paise={p.outstanding_paise} direction="OUT" /></td>
              <td className="wrap small" data-l={t('khataPage.nextDue')}>{p.next_due ? <><span className="mono">{shortDate(p.next_due.date)}</span><span className="sub">{rupees(p.next_due.amount_paise)}</span></> : <span className="faint">·</span>}</td>
              <td className="small hide-mobile">{t('common.days', { count: p.lead_time_days })}</td>
              <td className="small wrap hide-mobile">
                {p.msme_category ? (p.msme_category === 'MEDIUM' ? t('khataPage.medium') : <>{p.msme_category === 'MICRO' ? t('khataPage.micro') : t('khataPage.small')}<span className="sub">Pay within 45 days. Late payment delays your tax deduction (Sec 37(2)(g) of the Income-tax Act, 2025; earlier 43B(h)).</span></>) : <span className="faint">{t('khataPage.notRegistered')}</span>}
              </td>
              <td className="right c-wide" onClick={(e) => e.stopPropagation()}><div className="row-actions">
                <button className="btn btn-sm btn-secondary" onClick={() => ui.openPayment({ partyId: p.id, direction: 'OUT' })}>{t('khataPage.pay')}</button>{' '}
                <DatasheetButton compact className="btn btn-sm btn-quiet" label="Download supplier datasheet (CSV)" target={{ kind: 'party', id: p.id, name: p.name }} />
              </div></td>
            </tr>
          ))}
        </tbody>
        <tfoot>
          <tr><td className="c-hide" /><td className="muted c-main">{t('khataPage.totalYouOwe')}</td><td className="hide-mobile" /><td className="c-hide" /><td className="money money-first c-amt"><span>{rupees(total)}</span></td><td className="c-hide" colSpan={4} /></tr>
        </tfoot>
      </table>
    </div>
  )
}

const EMPTY_PARTY = { name: '', city: '', phone: '', terms_type: 'CREDIT', terms_days: '30', lead_time_days: '0', msme_category: '', tags: '' }

function AddParty({ open, kind, onClose }: { open: boolean; kind: 'CUSTOMER' | 'SUPPLIER'; onClose: () => void }) {
  const { t } = useTranslation()
  const [form, setForm] = useState(EMPTY_PARTY)
  const write = useWrite((body: unknown) => api.post('/parties', body))
  const days = parseWhole(form.terms_days, 0, 365, 'Credit days')
  const lead = parseWhole(form.lead_time_days, 0, 365, 'Lead time')
  const set = (k: keyof typeof form) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => setForm({ ...form, [k]: e.target.value })
  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!days.ok || !lead.ok || write.isPending) return
    try {
      await write.mutateAsync({
        kind, name: form.name.trim(), city: form.city.trim() || null, phone: form.phone.trim() || null, terms_type: form.terms_type,
        terms_days: days.value, lead_time_days: lead.value,
        msme_category: form.msme_category || null, tags: form.tags ? form.tags.split(',').map((t) => t.trim()).filter(Boolean).slice(0, 8) : [],
      })
    } catch {
      return // the error is shown in the dialog; keep what was typed
    }
    setForm(EMPTY_PARTY)
    write.reset()
    onClose()
  }
  const close = () => { setForm(EMPTY_PARTY); write.reset(); onClose() }
  return (
    <Dialog open={open} onClose={close} title={`Add ${kind === 'CUSTOMER' ? 'customer' : 'supplier'}`}>
      <form onSubmit={submit}>
        <div className="form-grid">
          <label className="field" style={{ gridColumn: '1 / -1' }}><span className="field-label">{t('khataPage.name')}</span><input className="input" required maxLength={120} value={form.name} onChange={set('name')} /></label>
          <label className="field"><span className="field-label">{t('khataPage.city')}</span><input className="input" maxLength={80} value={form.city} onChange={set('city')} /></label>
          <label className="field"><span className="field-label">{t('khataPage.whatsapp')}</span><input className="input mono" inputMode="numeric" maxLength={10} pattern="[0-9]{10}" value={form.phone} onChange={set('phone')} /></label>
          <label className="field"><span className="field-label">{t('khataPage.terms')}</span>
            <select className="select" value={form.terms_type} onChange={set('terms_type')}>
              <option value="CREDIT">{t('khataPage.credit')}</option>{kind === 'SUPPLIER' && <option value="ADVANCE">{t('khataPage.advance')}</option>}{kind === 'SUPPLIER' && <option value="ON_DELIVERY">{t('khataPage.onDelivery')}</option>}
            </select>
          </label>
          <label className="field"><span className="field-label">{t('khataPage.creditDaysLabel')}</span><input className="input mono" inputMode="numeric" aria-invalid={!days.ok} value={form.terms_days} onChange={set('terms_days')} />{!days.ok && <span className="micro" role="alert" style={{ color: 'var(--out)' }}>{days.error}</span>}</label>
          {kind === 'SUPPLIER' && <label className="field"><span className="field-label">{t('khataPage.leadDays')}</span><input className="input mono" inputMode="numeric" aria-invalid={!lead.ok} value={form.lead_time_days} onChange={set('lead_time_days')} />{!lead.ok && <span className="micro" role="alert" style={{ color: 'var(--out)' }}>{lead.error}</span>}</label>}
          {kind === 'SUPPLIER' && (
            <label className="field"><span className="field-label">{t('khataPage.msmeCategory')}</span>
              <select className="select" value={form.msme_category} onChange={set('msme_category')}><option value="">{t('khataPage.notRegistered')}</option><option value="MICRO">{t('khataPage.micro')}</option><option value="SMALL">{t('khataPage.small')}</option><option value="MEDIUM">{t('khataPage.medium')}</option></select>
            </label>
          )}
          <label className="field" style={{ gridColumn: '1 / -1' }}><span className="field-label">{kind === 'CUSTOMER' ? 'Buys' : 'Supplies'} (comma separated)</span><input className="input" maxLength={200} value={form.tags} onChange={set('tags')} /></label>
        </div>
        {write.isError && <div style={{ marginTop: 12 }}><ErrorNote text={errorText(write.error)} /></div>}
        <div className="dialog-actions">
          <button type="button" className="btn btn-secondary" onClick={close}>{t('common.cancel')}</button>
          <button className="btn btn-primary" disabled={write.isPending || !form.name.trim() || !days.ok || !lead.ok}>{t('khataPage.add')}</button>
        </div>
      </form>
    </Dialog>
  )
}
