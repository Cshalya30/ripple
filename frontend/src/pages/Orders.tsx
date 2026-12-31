import { ArrowCounterClockwiseIcon } from '@phosphor-icons/react'
import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { OrderRoad } from '../components/OrderRoad'
import { Offset, OrderPlace } from '../components/OrderTabs'
import { Amount, Dialog, ErrorNote, Section, SkeletonRows, Status } from '../components/ui'
import { api, errorText } from '../lib/api'
import { isFinance } from '../lib/roles'
import { addDays, dayDate, percent, rupees, shortDate } from '../lib/format'
import { useCatalogue, usePurchaseOrders, useSalesOrders, useWrite } from '../lib/queries'
import { useUI } from '../lib/store'
import type { Me } from '../lib/types'
import { parseMoney, parseQuantity } from '../lib/validate'

const STAGES = ['PLANNED', 'MATERIALS_READY', 'IN_PRODUCTION', 'READY', 'DELIVERED', 'PAID'] as const
type Stage = (typeof STAGES)[number]

export default function Orders({ me }: { me: Me }) {
  const { t } = useTranslation()
  const [params] = useSearchParams()
  const asked = params.get('tab')
  const finance = isFinance(me.user.role)
  const tab = asked === 'purchase' ? 'purchase' : asked === 'new' && finance ? 'new' : 'sales'
  return (
    <OrderPlace at={tab} finance={finance} actions={finance && tab !== 'new' ? <Link className="btn btn-primary" to="/app/orders?tab=new">{t('f.add')}</Link> : undefined}>
      {tab === 'sales' && <><OrderRoad /><Sales finance={finance} /></>}
      {tab === 'purchase' && <Purchases finance={finance} preset={params.get('new') === '1' ? (params.get('material') ?? '') : null} />}
      {tab === 'new' && <WhatIf />}
    </OrderPlace>
  )
}

function Sales({ finance }: { finance: boolean }) {
  const { t } = useTranslation()
  const stage = (s: string) => t(`ord.s_${s as Stage}`)
  const orders = useSalesOrders()
  const ui = useUI()
  const navigate = useNavigate()
  const advance = useWrite(({ id, stage }: { id: string; stage: string }) => api.patch(`/sales-orders/${encodeURIComponent(id)}`, { stage }))
  const [undo, setUndo] = useState<{ order: any; to: string } | null>(null)
  if (orders.isLoading) return <SkeletonRows rows={6} h={48} />
  if (orders.isError) return <ErrorNote text={errorText(orders.error)} retry={() => orders.refetch()} />
  if (!orders.data!.orders.length) return <p className="muted">{t('ord.noSales')}</p>
  return (
    <>
      {advance.isError && <ErrorNote text={errorText(advance.error)} />}
      <div className="table-wrap">
        <table className="table tight cards">
          <thead>
            <tr><th>{t('ord.order')}</th><th>{t('ord.item')}</th>{finance && <th className="money">{t('ord.value')}</th>}<th style={{ width: '26%' }}>{t('ord.promised')} → {t('ord.likely')}</th><th>{t('ord.stage')}</th><th>{t('ord.materials')}</th><th /></tr>
          </thead>
          <tbody>
            {orders.data!.orders.map((o) => {
              const index = STAGES.indexOf(o.stage)
              // With the material on the rack, the next real step is starting: the server records both.
              const step = o.stage === 'PLANNED' && o.materials?.status === 'READY' ? 'IN_PRODUCTION' as const : STAGES[index + 1]
              const previous = index > 0 && o.stage !== 'PAID' && (finance || o.stage !== 'DELIVERED') ? STAGES[index - 1] : null
              const change = o.last_change as { direction: string; from: string; to: string } | null
              return (
                <tr key={o.id}>
                  <td className="wrap c-main"><span className="nowrap">{o.number}</span><span className="sub">{o.customer}</span></td>
                  <td className="wrap small c-wide" style={{ minWidth: 150 }}>{o.product}<span className="sub mono">× {o.qty}</span></td>
                  {finance && <td className="money c-amt"><Amount paise={o.value_paise} /></td>}
                  <td className="c-wide">
                    {o.stage === 'DELIVERED' || o.stage === 'PAID' ? <span className="muted">{t('ord.done')}</span> : (
                      <Offset likely={o.forecast_delivery} days={o.forecast_lateness_days ?? 0}
                        words={{ promised: shortDate(o.promised_date), late: o.forecast_delivery ? `${shortDate(o.forecast_delivery)}, ${t('ord.lateBy', { days: o.forecast_lateness_days })}` : t('ord.beyond'), onTime: t('ord.onTime') }} />
                    )}
                  </td>
                  <td className="wrap" data-l={t('ord.stage')} style={{ minWidth: 130 }}>
                    <div className="stepper" role="img" aria-label={stage(o.stage)}>{STAGES.map((s, i) => <span key={s} className={i < index ? 'done' : i === index ? 'now' : ''} />)}</div>
                    <span className="sub">{stage(o.stage)}</span>
                    {change?.direction === 'BACK' && change.to === o.stage && <span className="sub">{t('ord.back', { stage: stage(change.from) })}</span>}
                  </td>
                  <td className="small wrap" data-l={t('ord.materials')}>
                    {o.materials?.status === 'SHORT'
                      ? <button className="linkish plain" disabled={!finance}
                        onClick={() => navigate('/app/inventory')}>
                        <Status tone="out">{t('ord.short', { what: o.materials.short_label })}</Status>
                        <span className="sub">{o.materials.material}</span>
                      </button>
                      : o.materials?.status === 'READY' ? <Status tone="in">{t('ord.s_READY')}</Status> : <span className="faint">·</span>}
                  </td>
                  <td className="right c-wide"><div className="row-actions">
                    {previous && (
                      <button className="btn btn-sm btn-quiet" disabled={advance.isPending} onClick={() => setUndo({ order: o, to: previous })}>
                        <ArrowCounterClockwiseIcon size={16} /> {t('ord.undo')}
                      </button>
                    )}{' '}
                    {o.stage === 'PLANNED' && o.materials?.status === 'SHORT' && finance ? (
                      <button className="btn btn-sm btn-secondary" onClick={() => navigate('/app/orders?tab=purchase')}>{t('r.orderIt')}</button>
                    ) : step && step !== 'PAID' && (
                      <button className="btn btn-sm btn-secondary" disabled={advance.isPending} onClick={() => advance.mutate({ id: o.id, stage: step },
                        { onSuccess: () => ui.toast(t('ord.moved', { order: o.number, stage: stage(step) })) })}>
                        {t(`ord.do_${step as 'READY'}`)}
                      </button>
                    )}
                    {o.stage === 'PAID' && <span className="small faint">{t('ord.s_PAID')}</span>}
                  </div></td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
      <p className="small muted" style={{ marginTop: 14, maxWidth: '70ch' }}>{t('ord.note')}</p>
      <UndoDialog open={!!undo} title={undo ? `${undo.order.number}: ${t('ord.undo')}, ${stage(undo.to)}` : ''} effects={undo ? stageUndoEffects(undo.order, undo.to) : []}
        busy={advance.isPending} error={advance.isError ? errorText(advance.error) : null} confirmLabel={t('ord.undo')}
        onClose={() => { setUndo(null); advance.reset() }}
        onConfirm={() => undo && advance.mutate({ id: undo.order.id, stage: undo.to }, {
          onSuccess: () => { ui.toast(t('ord.moved', { order: undo.order.number, stage: stage(undo.to) })); setUndo(null) },
        })} />
    </>
  )
}

function Purchases({ finance, preset }: { finance: boolean; preset: string | null }) {
  const { t } = useTranslation()
  const orders = usePurchaseOrders()
  const ui = useUI()
  const [creating, setCreating] = useState(preset !== null && finance)
  const mark = useWrite(({ id, status }: { id: string; status: string }) => api.patch(`/purchase-orders/${encodeURIComponent(id)}`, { status }))
  const [undo, setUndo] = useState<any>(null)
  if (orders.isLoading) return <SkeletonRows rows={5} h={48} />
  if (orders.isError) return <ErrorNote text={errorText(orders.error)} retry={() => orders.refetch()} />
  return (
    <>
      {finance && <div className="row" style={{ marginBottom: 12 }}><span className="spacer" /><button className="btn btn-secondary" aria-expanded={creating} onClick={() => setCreating(!creating)}>{t('ord.newPo')}</button></div>}
      {creating && <NewPO initialMaterial={preset} onDone={() => setCreating(false)} />}
      {mark.isError && <ErrorNote text={errorText(mark.error)} />}
      {!orders.data!.orders.length && <p className="muted">{t('ord.noPurchases')}</p>}
      <div className="table-wrap" hidden={!orders.data!.orders.length}>
        <table className="table tight cards">
          <thead><tr><th>{t('ord.order')}</th><th>{t('ord.material')}</th>{finance && <th className="money">{t('ord.value')}</th>}<th>{t('ord.terms')}</th><th>{t('ord.arrives')}</th><th>{t('ord.payment')}</th><th>{t('ord.status')}</th><th /></tr></thead>
          <tbody>
            {orders.data!.orders.map((o) => (
              <tr key={o.id}>
                <td className="wrap c-main"><span className="nowrap">{o.number}</span><span className="sub">{o.supplier}</span></td>
                <td className="small wrap c-wide">{o.material}<span className="sub">× {o.qty_label}</span></td>
                {finance && <td className="money c-amt"><Amount paise={o.value_paise} direction="OUT" /></td>}
                <td className="small" data-l={t('ord.terms')}>{o.terms_type === 'CREDIT' ? t('khataPage.credit') : o.terms_type === 'ADVANCE' ? t('khataPage.advance') : t('khataPage.onDelivery')}</td>
                <td className="small wrap" data-l={t('ord.arrives')}>
                  {o.forecast_arrival ? <span className="mono">{shortDate(o.forecast_arrival)}</span> : o.status === 'ARRIVED' || o.status === 'CLOSED' ? <span className="faint">{t('ord.arrived')}</span> : <span className="amt-out">{t('ord.beyond')}</span>}
                  {o.held_until_paid && <span className="sub">{t('ord.heldUntil', { who: o.held_until_paid })}</span>}
                </td>
                <td className="small nowrap" data-l={t('ord.payment')}>{o.forecast_payment ? <><span className="mono">{shortDate(o.forecast_payment)}</span>{o.payment_due && o.payment_due !== o.forecast_payment && <span className="sub">{t('ord.dueOn', { date: shortDate(o.payment_due) })}</span>}</> : <span className="faint">·</span>}</td>
                <td data-l={t('ord.status')}>{o.status === 'ARRIVED' || o.status === 'CLOSED' ? <Status tone="in">{t('ord.arrived')}</Status> : <Status tone="wait">{t(o.status === 'PAID' ? 'ord.paidWaiting' : o.status === 'CANCELLED' ? 'ord.cancelled' : 'ord.ordered')}</Status>}</td>
                <td className="right c-wide"><div className="row-actions">
                  {(o.status === 'ARRIVED' || (finance && (o.status === 'PAID' || o.status === 'CANCELLED'))) && (
                    <button className="btn btn-sm btn-quiet" disabled={mark.isPending} onClick={() => setUndo(o)}>
                      <ArrowCounterClockwiseIcon size={16} /> {t(o.status === 'ARRIVED' ? 'ord.undoReceived' : o.status === 'PAID' ? 'ord.undoPayment' : 'ord.reopen')}
                    </button>
                  )}{' '}
                  {finance && o.status === 'ORDERED' && <button className="btn btn-sm btn-quiet" disabled={mark.isPending} onClick={() => mark.mutate({ id: o.id, status: 'CANCELLED' }, { onSuccess: () => ui.toast(t('ord.cancelledToast', { number: o.number })) })}>{t('common.cancel')}</button>}
                  {finance && o.status === 'ORDERED' && o.terms_type !== 'CREDIT' && <button className="btn btn-sm btn-quiet" disabled={mark.isPending} onClick={() => mark.mutate({ id: o.id, status: 'PAID' })}>{t('common.markPaid')}</button>}{' '}
                  {(o.status === 'ORDERED' || o.status === 'PAID') && <button className="btn btn-sm btn-secondary" disabled={mark.isPending} onClick={() => mark.mutate({ id: o.id, status: 'ARRIVED' }, { onSuccess: () => ui.toast(t('ord.receivedToast', { number: o.number })) })}>{t('common.received')}</button>}
                </div></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <UndoDialog open={!!undo} title={undo ? `${undo.status === 'ARRIVED' ? 'Undo the receipt of' : undo.status === 'PAID' ? 'Undo the payment on' : 'Reopen'} ${undo.number}?` : ''}
        effects={undo ? poUndoEffects(undo) : []} busy={mark.isPending} error={mark.isError ? errorText(mark.error) : null}
        confirmLabel={undo ? (undo.status === 'CANCELLED' ? 'Reopen order' : 'Undo') : ''}
        onClose={() => { setUndo(null); mark.reset() }}
        onConfirm={() => undo && mark.mutate({ id: undo.id, status: 'UNDO' }, { onSuccess: () => { ui.toast(`${undo.number} stepped back. Stock, bills and forecast updated.`); setUndo(null) } })} />
    </>
  )
}

/** What a step back will reverse, in plain words. Mirrors repo.advance_stage on the server. */
function stageUndoEffects(o: any, to: string): string[] {
  const from = STAGES.indexOf(o.stage)
  const target = STAGES.indexOf(to as (typeof STAGES)[number])
  const out: string[] = []
  if (from >= 4 && target < 4) out.push(`Cancels invoice ${o.number}-INV and puts ${o.qty} finished pieces back in stock.`)
  if (from >= 3 && target < 3) out.push(`Takes the ${o.qty} finished pieces back out of stock.`)
  if (from >= 2 && target < 2) out.push('Returns the materials used to raw stock and removes the production cost entry.')
  if (!out.length) out.push('Only the stage changes. No stock or money moves.')
  out.push('The forecast and every screen that uses these figures are recalculated.')
  return out
}

function poUndoEffects(po: any): string[] {
  if (po.status === 'ARRIVED') return [`Takes ${po.qty_label} of ${po.material} back out of stock.`, 'Removes the supplier bill created on arrival, if there is one.', 'The order goes back to waiting for the delivery.', 'The forecast is recalculated.']
  if (po.status === 'PAID') return ['Removes the advance payment recorded for this order.', 'The order goes back to ordered, not paid.', 'The forecast is recalculated.']
  return ['The order is open again and counted in the forecast.']
}

function UndoDialog({ open, title, effects, busy, error, confirmLabel, onClose, onConfirm }: {
  open: boolean; title: string; effects: string[]; busy: boolean; error: string | null; confirmLabel: string; onClose: () => void; onConfirm: () => void
}) {
  return (
    <Dialog open={open} onClose={onClose} title={title} description="Only the records this step created are taken out. Nothing else is touched.">
      <ul className="small" style={{ margin: '0 0 12px', paddingLeft: 18, lineHeight: 1.6 }}>{effects.map((e) => <li key={e}>{e}</li>)}</ul>
      {error && <ErrorNote text={error} />}
      <div className="dialog-actions">
        <button className="btn btn-secondary" onClick={onClose}>Keep as is</button>
        <button className="btn btn-primary" disabled={busy} onClick={onConfirm}>{busy ? 'Working' : confirmLabel}</button>
      </div>
    </Dialog>
  )
}

function NewPO({ onDone, initialMaterial }: { onDone: () => void; initialMaterial?: string | null }) {
  const cat = useCatalogue()
  const ui = useUI()
  const [supplier, setSupplier] = useState('')
  const [material, setMaterial] = useState('')
  const [qty, setQty] = useState('')
  const write = useWrite((body: unknown) => api.post('/purchase-orders', body))
  // Arriving from Inventory's Order button: start with that material and its usual supplier.
  useEffect(() => {
    if (!initialMaterial || material || !cat.data) return
    const found = cat.data.materials.find((x: any) => x.id === initialMaterial)
    if (found) { setMaterial(found.id); if (found.primary_supplier_id) setSupplier(found.primary_supplier_id) }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [initialMaterial, cat.data])
  const qtyCheck = parseQuantity(qty, 'Quantity', { decimals: 3, max: 10 ** 7 })
  const m = cat.data?.materials.find((x: any) => x.id === material)
  return (
    <div className="notice" style={{ marginBottom: 16 }}>
      <div className="form-grid">
        <label className="field"><span className="field-label">Material</span>
          <select className="select" value={material} onChange={(e) => { setMaterial(e.target.value); const mm = cat.data.materials.find((x: any) => x.id === e.target.value); if (mm?.primary_supplier_id) setSupplier(mm.primary_supplier_id) }}>
            <option value="">Choose</option>{cat.data?.materials.map((x: any) => <option key={x.id} value={x.id}>{x.name}</option>)}
          </select>
        </label>
        <label className="field"><span className="field-label">Supplier</span>
          <select className="select" value={supplier} onChange={(e) => setSupplier(e.target.value)}>
            <option value="">Choose</option>{cat.data?.suppliers.map((x: any) => <option key={x.id} value={x.id}>{x.name}</option>)}
          </select>
        </label>
        <label className="field"><span className="field-label">Quantity{m ? ` (${m.unit})` : ''}</span><input className="input mono" inputMode="decimal" value={qty} aria-invalid={qty !== '' && !qtyCheck.ok} onChange={(e) => setQty(e.target.value)} />
          {qty !== '' && !qtyCheck.ok && <span className="micro" role="alert" style={{ color: 'var(--out)' }}>{qtyCheck.error}</span>}</label>
      </div>
      {write.isError && <ErrorNote text={errorText(write.error)} />}
      <div className="dialog-actions" style={{ marginTop: 12 }}>
        <button className="btn btn-quiet" onClick={onDone}>Cancel</button>
        <button className="btn btn-primary" disabled={!supplier || !material || !qtyCheck.ok || write.isPending}
          onClick={() => qtyCheck.ok && write.mutate({ supplier_id: supplier, material_id: material, qty: Math.round(qtyCheck.value * (m?.unit_factor || 1)) },
            { onSuccess: () => { ui.toast('Purchase order created. It is now in the forecast.'); onDone() } })}>
          Create purchase order
        </button>
      </div>
    </div>
  )
}

function WhatIf() {
  const { t } = useTranslation()
  const cat = useCatalogue()
  const me = cat.data
  const ui = useUI()
  const [customer, setCustomer] = useState('')
  const [product, setProduct] = useState('')
  const [qty, setQty] = useState('40')
  const [price, setPrice] = useState('')
  const [promised, setPromised] = useState('')
  const [result, setResult] = useState<any>(null)
  const [error, setError] = useState<unknown>(null)
  const [busy, setBusy] = useState(false)
  const accept = useWrite((body: unknown) => api.post('/sales-orders', body))
  const p = me?.products.find((x: any) => x.id === product)
  const qtyCheck = parseQuantity(qty, 'Quantity', { decimals: 0, max: 10 ** 7 })
  const priceCheck = price.trim() ? parseMoney(price, { label: 'Price' }) : null
  const body = () => ({
    customer_id: customer, product_id: product, qty: qtyCheck.ok ? qtyCheck.value : 0, unit_price_paise: priceCheck?.ok ? priceCheck.value : undefined,
    promised_date: promised, with_supporting_po: true,
  })
  const check = async () => {
    setBusy(true); setError(null)
    try { setResult(await api.post('/orders/what-if', body())) } catch (err) { setError(err) } finally { setBusy(false) }
  }
  const ready = customer && product && qtyCheck.ok && (priceCheck === null || priceCheck.ok) && promised

  return (
    <div style={{ maxWidth: 820 }}>
      <p className="lead" style={{ marginTop: 0 }}>{t('ord.tryWhy')}</p>
      <div className="form-grid">
        <label className="field"><span className="field-label">{t('ord.customer')}</span>
          <select className="select" value={customer} onChange={(e) => setCustomer(e.target.value)}><option value="">{t('ord.choose')}</option>{me?.customers.map((c: any) => <option key={c.id} value={c.id}>{c.name}</option>)}</select>
        </label>
        <label className="field"><span className="field-label">{t('ord.product')}</span>
          <select className="select" value={product} onChange={(e) => { setProduct(e.target.value); const pp = me.products.find((x: any) => x.id === e.target.value); if (pp) setPrice(String(pp.unit_price_paise / 100)) }}>
            <option value="">{t('ord.choose')}</option>{me?.products.map((x: any) => <option key={x.id} value={x.id}>{x.name}</option>)}
          </select>
        </label>
        <label className="field"><span className="field-label">{t('ord.qty')}</span><input className="input mono" inputMode="numeric" value={qty} aria-invalid={!qtyCheck.ok} onChange={(e) => setQty(e.target.value)} />
          {!qtyCheck.ok && <span className="micro" role="alert" style={{ color: 'var(--out)' }}>{qtyCheck.error}</span>}</label>
        <label className="field"><span className="field-label">{t('ord.price')}</span><input className="input mono" inputMode="decimal" value={price} aria-invalid={priceCheck !== null && !priceCheck.ok} onChange={(e) => setPrice(e.target.value)} />
          {priceCheck && !priceCheck.ok && <span className="micro" role="alert" style={{ color: 'var(--out)' }}>{priceCheck.error}</span>}</label>
        <label className="field"><span className="field-label">{t('ord.by')}</span><input className="input mono" type="date" value={promised} min={addDays(new Date().toISOString().slice(0, 10), 1)} onChange={(e) => setPromised(e.target.value)} /></label>
      </div>
      <div className="row" style={{ marginTop: 14 }}>
        <button className="btn btn-primary" disabled={!ready || busy} onClick={check}>{busy ? t('ord.checking') : t('ord.checkNow')}</button>
        {p && <span className="muted">{t('ord.makeDays', { days: p.production_days })}</span>}
      </div>
      {error !== null && <div style={{ marginTop: 12 }}><ErrorNote text={errorText(error)} /></div>}
      {result && (
        <Section title={t('ord.ifYes')}>
          <table className="table tight">
            <tbody>
              <tr>
                <td className="muted" style={{ width: '34%' }}>{t('ord.materials')}</td>
                <td className="wrap small">
                  {result.materials.map((m: any) => (
                    <div key={m.material_id}>
                      needs {m.needed_label} {m.material} · {m.free_label} free{m.short_label ? <span className="amt-out"> · short {m.short_label}</span> : ''}
                      {m.supporting_po && <span className="sub">{m.supporting_po.supplier} can deliver {m.supporting_po.qty_label} in {m.supporting_po.lead_time_days} days · cost {rupees(m.supporting_po.amount_paise)} · {m.supporting_po.terms_type === 'CREDIT' ? 'on credit' : 'paid in advance'}</span>}
                    </div>
                  ))}
                </td>
              </tr>
              <tr><td className="muted">{t('ord.value')}</td><td><Amount paise={result.value_paise} direction="IN" sign={false} /></td></tr>
              <tr>
                <td className="muted">{t('ord.delivery')}</td>
                <td>{result.delivery.forecast ? <>{dayDate(result.delivery.forecast)} {result.delivery.lateness_days ? <Status tone="attn">{t('ord.lateBy', { days: result.delivery.lateness_days })}</Status> : <Status tone="in">{t('ord.onTime')}</Status>}</> : <Status tone="out">{t('ord.beyond')}</Status>}</td>
              </tr>
              <tr>
                <td className="muted">{t('ord.low')}</td>
                <td className="mono">
                  {result.low_point_before ? `${rupees(result.low_point_before.net_paise)} on ${shortDate(result.low_point_before.date)}` : '·'} → <span className={result.low_point_after?.net_paise < 0 ? 'amt-out' : ''}>{result.low_point_after ? `${rupees(result.low_point_after.net_paise)} on ${shortDate(result.low_point_after.date)}` : '·'}</span>
                </td>
              </tr>
              <tr>
                <td className="muted">{t('ord.chance')}</td>
                <td className="mono">{result.risk_samples ? `${percent(result.risk_30_before)} → ${percent(result.risk_30_after)}` : t('ord.noHistory')}</td>
              </tr>
              <tr>
                <td className="muted">{t('ord.others')}</td>
                <td>{result.other_orders_delayed.length ? result.other_orders_delayed.map((o: any) => <div key={o.order_id}><Status tone="attn">{o.order_id}: {o.delta_days !== null ? t('ord.lateBy', { days: o.delta_days }) : t('ord.beyond')}</Status></div>) : t('ord.noneLate')}</td>
              </tr>
            </tbody>
          </table>
          <div className="row" style={{ marginTop: 14 }}>
            <button className="btn btn-primary" disabled={accept.isPending} onClick={() => accept.mutate(body(), { onSuccess: () => { ui.toast(t('ord.accepted')); setResult(null) } })}>{t('ord.accept')}</button>
            <button className="btn btn-quiet" onClick={() => setResult(null)}>{t('ord.notNow')}</button>
          </div>
          {accept.isError && <ErrorNote text={errorText(accept.error)} />}
        </Section>
      )}
    </div>
  )
}
