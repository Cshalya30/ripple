import { motion } from 'motion/react'
import { useLayoutEffect, useRef, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { addDays, daysBetween, longDate, shortDate } from '../lib/format'
import { useMe, usePurchaseOrders, useSalesOrders } from '../lib/queries'
import { EASE, useCalm } from './kit'

const ROW = 84

/** Every open order on one road of days: the ring is the day you promised, the van is the day it will leave. A wire comes down from the material it waits for. */
export function OrderRoad() {
  const { t } = useTranslation()
  const calm = useCalm()
  const today = useMe().data?.today
  const sales = (useSalesOrders().data?.orders ?? []).filter((o) => o.promised_date && o.stage !== 'DELIVERED' && o.stage !== 'PAID').sort((a, b) => a.promised_date.localeCompare(b.promised_date)).slice(0, 8)
  const coming = (usePurchaseOrders().data?.orders ?? []).filter((p) => p.forecast_arrival && p.status !== 'ARRIVED' && p.status !== 'CLOSED' && p.status !== 'CANCELLED').slice(0, 4)
  const box = useRef<HTMLDivElement>(null)
  const [W, setW] = useState(0)
  const ready = !!today && sales.length > 0
  useLayoutEffect(() => { if (!box.current) return; const o = new ResizeObserver(([e]) => setW(e.contentRect.width)); o.observe(box.current); return () => o.disconnect() }, [ready])
  if (!ready) return null
  const small = W < 620
  const L = small ? 0 : 232, R = small ? 40 : 90, top = 40
  const day = (iso: string) => daysBetween(today, iso)
  const end = Math.max(14, Math.min(90, Math.max(...[...sales.flatMap((o) => [o.promised_date, o.forecast_delivery ?? o.promised_date]), ...coming.map((p) => p.forecast_arrival)].map(day)) + 3))
  const X = (n: number) => L + 14 + (Math.max(0, Math.min(end, n)) / end) * (W - L - R - 14)
  const every = [1, 2, 7, 14].find((k) => (k / end) * (W - L - R) > 66) ?? 28
  const y = (i: number) => top + i * ROW + (small ? 58 : ROW / 2)
  const rows = [...coming.map((p) => ({ kind: 'in' as const, p })), ...sales.map((o) => ({ kind: 'out' as const, o }))]
  const H = top + rows.length * ROW + 6
  return (
    <div className="roadmap" ref={box} style={{ height: H }}>
      {W > 0 && <>
        <svg width={W} height={H} role="img" aria-label={sales.map((o) => `${o.number}: ${t('v.promised', { date: longDate(o.promised_date) })}, ${o.forecast_delivery ? longDate(o.forecast_delivery) : t('ord.beyond')}`).join('. ')}>
          {Array.from({ length: end + 1 }, (_, i) => <path key={i} className={i % every ? 'tk' : 'tk on'} d={`M${X(i)} ${i % every ? 26 : 20}V32`} />)}
          {Array.from({ length: Math.floor(end / every) + 1 }, (_, i) => i * every).map((i) => <g key={i}><text x={X(i)} y="14" textAnchor={i ? 'middle' : 'start'}>{i ? shortDate(addDays(today, i)) : t('go.today')}</text><path className="gr" d={`M${X(i)} 34V${H}`} /></g>)}
          {rows.map((r, i) => {
            if (r.kind === 'in') return <g key={r.p.id}><path className="lane-in" d={`M${X(0)} ${y(i)}H${X(day(r.p.forecast_arrival))}`} />
              {sales.map((o, k) => o.materials?.status === 'SHORT' && o.materials.material === r.p.material && (() => { const x1 = X(day(r.p.forecast_arrival)), x2 = X(day(o.production_start ?? r.p.forecast_arrival)), y1 = y(i), y2 = y(coming.length + k); return <g key={o.id}>{[-5, 0, 5].map((d) => <path key={d} className="feed" d={`M${x1 + d} ${y1 + 10}C${x1 + d} ${(y1 + y2) / 2} ${x2 + d} ${(y1 + y2) / 2} ${x2 + d} ${y2 - 8}`} />)}</g> })())}</g>
            const p = X(day(r.o.promised_date)), late = !r.o.forecast_delivery || r.o.forecast_lateness_days > 0, f = r.o.forecast_delivery ? X(day(r.o.forecast_delivery)) : W - R, s = r.o.production_start ? X(day(r.o.production_start)) : X(0)
            return <g key={r.o.id}><path className="lane-base" d={`M${X(0)} ${y(i)}H${W - R}`} />
              <motion.path className={`lane-make${late ? ' late' : ''}`} d={`M${Math.min(s, f)} ${y(i)}H${f}`} initial={{ pathLength: calm ? 1 : 0 }} animate={{ pathLength: 1 }} transition={{ duration: 0.6, delay: calm ? 0 : 0.1 * i, ease: EASE }} />
              <circle className={`ring${late ? ' late' : ''}`} cx={p} cy={y(i)} r="7" /></g>
          })}
        </svg>
        {rows.map((r, i) => {
          const at = r.kind === 'in' ? r.p.forecast_arrival as string : r.o.forecast_delivery as string | null
          const late = r.kind === 'out' && (!at || r.o.forecast_lateness_days > 0), x = at ? X(day(at)) : W - R
          return (
            <div key={r.kind === 'in' ? r.p.id : r.o.id}>
              <div className="rm-name" style={small ? { top: y(i) - 52, width: W } : { top: y(i) - 24, width: L - 10 }}><b>{r.kind === 'in' ? r.p.material : `${r.o.product}, ${r.o.qty.toLocaleString('en-IN')}`}</b><span>{r.kind === 'in' ? `${r.p.number}, ${r.p.supplier}` : `${r.o.number}, ${r.o.customer}`}</span></div>
              <motion.div className={`rm-pin${late ? ' late' : ''}${r.kind === 'in' ? ' in' : ''}`} style={{ top: y(i) - 17, left: 0 }} initial={{ x: calm ? x : X(0), opacity: 0 }} animate={{ x, opacity: 1 }} transition={calm ? { duration: 0 } : { type: 'spring', stiffness: 80, damping: 18, delay: 0.1 * i }}>
                <span className={x > W - 150 ? 'left' : ''}>{at ? shortDate(at) : t('ord.beyond')}</span>
              </motion.div>
            </div>
          )
        })}
      </>}
    </div>
  )
}
