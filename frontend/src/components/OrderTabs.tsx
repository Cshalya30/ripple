import { useTranslation } from 'react-i18next'
import { Link } from 'react-router-dom'

/** One row of tabs for the Orders and Stock place, shown on both of its screens. */
export function OrderTabs({ at, finance }: { at: 'sales' | 'purchase' | 'new' | 'stock'; finance: boolean }) {
  const { t } = useTranslation()
  const tabs = [
    { key: 'sales', to: '/app/orders', label: t('ord.sales') },
    { key: 'purchase', to: '/app/orders?tab=purchase', label: t('ord.purchases') },
    { key: 'stock', to: '/app/inventory', label: t('ord.stock') },
    ...(finance ? [{ key: 'new', to: '/app/orders?tab=new', label: t('ord.check') }] : []),
  ]
  return (
    <nav className="tabs" aria-label={t('go.orders')}>
      {tabs.map((tab) => <Link key={tab.key} className="tab" to={tab.to} aria-current={tab.key === at ? 'page' : undefined}>{tab.label}</Link>)}
    </nav>
  )
}
