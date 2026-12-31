import type { ReactNode } from 'react'
import { useTranslation } from 'react-i18next'
import { useInventory, useSalesOrders } from '../lib/queries'
import { FlapLink, Flaps, Place } from './Place'

/** Orders and Stock are one place with four papers, on two addresses. */
export function OrderPlace({ at, finance, actions, children }: { at: 'sales' | 'purchase' | 'new' | 'stock'; finance: boolean; actions?: ReactNode; children: ReactNode }) {
  const { t } = useTranslation()
  const orders = useSalesOrders().data?.orders ?? []
  const short = useInventory().data?.summary.short_count as number | undefined
  const open = orders.filter((o) => o.stage !== 'DELIVERED' && o.stage !== 'PAID')
  const late = open.filter((o) => o.forecast_lateness_days || !o.forecast_delivery).length
  const tabs = [
    { key: 'sales', to: '/app/orders', label: t('ord.sales') },
    { key: 'purchase', to: '/app/orders?tab=purchase', label: t('ord.purchases') },
    { key: 'stock', to: '/app/inventory', label: t('ord.stock') },
    ...(finance ? [{ key: 'new', to: '/app/orders?tab=new', label: t('ord.check') }] : []),
  ]
  return (
    <Place title={at === 'stock' ? t('ord.stock') : t('v.orders')} sub={t(at === 'stock' ? 'p.stockWhy' : 'p.ordersWhy')} actions={actions}
      facts={[
        { k: t('p.open'), n: open.length, m: late ? `${t('p.late')}: ${late}` : t('v.onTime'), tone: late ? 'warn' : 'good', to: '/app/orders' },
        ...(short !== undefined ? [{ k: t('p.short'), n: short, tone: short ? 'warn' as const : undefined, to: '/app/inventory' }] : []),
      ]}
      flaps={<Flaps label={t('go.orders')}>{tabs.map((tab) => <FlapLink key={tab.key} to={tab.to} on={tab.key === at}>{tab.label}</FlapLink>)}</Flaps>}>
      {children}
    </Place>
  )
}

/** Planned against likely, on one line: the promised day, the likely day, and how far apart they are. */
export function Offset({ likely, days, words }: { likely: string | null; days: number; words: { promised: string; late: string; onTime: string } }) {
  const far = Math.min(100, 24 + days * 7)
  return (
    <span className={`offset${days || !likely ? ' late' : ''}`}>
      <span className="offset-line" aria-hidden="true"><i /><u style={{ width: likely ? (days ? `${far - 24}%` : 0) : '76%' }} /><i className="to" style={{ left: likely ? (days ? `${far}%` : '24%') : '100%' }} /></span>
      <span className="offset-words"><span>{words.promised}</span><b>{days || !likely ? words.late : words.onTime}</b></span>
    </span>
  )
}
