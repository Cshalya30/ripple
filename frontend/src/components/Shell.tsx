import * as Popover from '@radix-ui/react-popover'
import {
  BankIcon as BankGlyph, BellIcon as Bell, CalendarCheckIcon as CalendarCheck, ChatCircleTextIcon as Chat, HandCoinsIcon as HandCoins, ListIcon, PackageIcon as Package,
} from '@phosphor-icons/react'
import { useQueryClient } from '@tanstack/react-query'
import { useEffect, type ReactNode } from 'react'
import type { TFunction } from 'i18next'
import { useTranslation } from 'react-i18next'
import { Link, NavLink, useLocation, useNavigate } from 'react-router-dom'
import { api } from '../lib/api'
import { LANGUAGES } from '../lib/languages'
import { homeFor, isFinance } from '../lib/roles'
import { clock, dayDate, daysBetween, rupees, shortDate } from '../lib/format'
import { useAlerts, useMe, useRisk, useRun } from '../lib/queries'
import { useUI } from '../lib/store'
import type { Me, Prefs } from '../lib/types'
import { CommandPalette } from './CommandPalette'
import { Logo } from './Glyph'
import { Composer } from './Composer'
import { MunimPanel } from './Munim'
import { PartyDrawer } from './PartyDrawer'
import { PaymentDialog } from './PaymentDialog'
import { VoiceCallDialog } from './VoiceCallDialog'
import { Seg, Status, Toasts } from './ui'

/** Five places. Each also lights up for the older screens that belong to it; everything else is under More. */
const PLACES = [
  { to: '/app/clients', label: 'ca.title', icon: BankGlyph, roles: ['CA'], also: [] },
  { to: '/app/today', label: 'go.today', icon: CalendarCheck, roles: ['OWNER', 'ACCOUNTANT'], also: [] },
  { to: '/app/khata', label: 'go.money', icon: HandCoins, roles: ['OWNER', 'ACCOUNTANT'], also: [] },
  { to: '/app/orders', label: 'go.orders', icon: Package, roles: ['OWNER', 'ACCOUNTANT', 'SUPERVISOR'], also: ['/app/inventory'] },
  { to: '/app/bank', label: 'bank.title', icon: BankGlyph, roles: ['OWNER', 'ACCOUNTANT'], also: ['/app/import'] },
  { to: '/app/ask', label: 'go.ask', icon: Chat, roles: ['OWNER', 'ACCOUNTANT', 'SUPERVISOR'], also: [] },
] as const

export function Shell({ children, me }: { children: ReactNode; me: Me }) {
  const { t } = useTranslation()
  const ui = useUI()
  const location = useLocation()
  const finance = isFinance(me.user.role)
  const ca = me.user.role === 'CA'
  const engineRoute = location.pathname.startsWith('/app/engine')
  const askRoute = location.pathname.startsWith('/app/ask')

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (ca) return
      const target = e.target as HTMLElement
      const typing = ['INPUT', 'TEXTAREA', 'SELECT'].includes(target.tagName) || target.isContentEditable
      if ((e.key === 'k' && (e.ctrlKey || e.metaKey)) || (e.key === '/' && !typing)) {
        e.preventDefault()
        ui.setCommandOpen(true)
      } else if (e.key === 'm' && !typing && !e.ctrlKey && !e.metaKey && !e.altKey) {
        ui.setMunimOpen(!useUI.getState().munimOpen)
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [ui, ca])

  return (
    <div className={`app${engineRoute ? ' engine-route rail-collapsed' : ''}`}>
      <aside className="rail" aria-label={t('shell.mainAria')}>
        <Link to={homeFor(me.user.role)} className="rail-brand" aria-label={t('shell.homeAria')}><Logo /></Link>
        <nav>
          {PLACES.filter((p) => (p.roles as readonly string[]).includes(me.user.role)).map((p) => (
            <NavLink key={p.to} to={p.to} className="rail-link" title={engineRoute ? t(p.label) : undefined} aria-current={[p.to, ...p.also].some((path) => location.pathname.startsWith(path)) ? 'page' : undefined}>
              <p.icon size={24} />
              <span className="rail-text">{t(p.label)}</span>{engineRoute && <span className="sr-only">{t(p.label)}</span>}
            </NavLink>
          ))}
        </nav>
      </aside>

      <header className="topbar">
        <Link to={homeFor(me.user.role)} className="topbar-mark" aria-label={t('shell.homeAria')}><Logo compact /></Link>
        <div className="topbar-biz">
          <strong className="truncate">{me.business.name}</strong>
          <span>{dayDate(me.today)}{engineRoute && ` · ${t('shell.day', { day: ui.day })}`}</span>
        </div>
        <span className="spacer" />
        {ui.scenario && (
          <span className="scenario-chip" role="status">
            <span className="truncate hide-mobile" style={{ maxWidth: 260 }}>{t('shell.scenario', { label: ui.scenario.label })}</span>
            <button onClick={() => ui.setScenario(null)}>{t('shell.exit')}</button>
          </span>
        )}
        {finance && <AlertsMenu />}
        <More me={me} />
      </header>

      <main className={`main${engineRoute ? ' density-instrument' : ''}`} id="main">{children}</main>
      {!ca && !askRoute && ui.munimOpen && <aside className="munim-dock" aria-label={t('go.ask')}><MunimPanel me={me} /></aside>}
      {finance && <ScenarioGuard />}
      {finance && engineRoute && <FinanceStatusBar />}

      {!ca && <CommandPalette me={me} />}
      {finance && <Composer />}
      {finance && <PaymentDialog />}
      {finance && <VoiceCallDialog />}
      {finance && <PartyDrawer me={me} />}
      <Toasts />
    </div>
  )
}

/** The screens that are not one of the five places, plus the two choices people change most: language and colours. */
function More({ me }: { me: Me }) {
  const { t } = useTranslation()
  const qc = useQueryClient()
  const ui = useUI()
  const finance = isFinance(me.user.role)
  const setPref = async (patch: Partial<Prefs>) => {
    try { qc.setQueryData(['me'], await api.put<Me>('/me/prefs', patch)) } catch { ui.toast(t('go.notSaved')) }
  }
  const links = [
    { to: '/app/import', name: t('tally.title'), why: t('go.tallyWhy') },
    { to: '/app/book', name: t('go.ahead'), why: t('go.aheadWhy') },
    { to: '/app/book?tab=risk', name: t('go.risk'), why: t('go.riskWhy') },
    { to: '/app/engine', name: t('go.engine'), why: t('go.engineWhy') },
  ]
  return (
    <Popover.Root>
      <Popover.Trigger className="top-btn" aria-label={t('go.more')}><ListIcon size={24} /><span className="hide-mobile">{t('go.more')}</span></Popover.Trigger>
      <Popover.Portal>
        <Popover.Content className="popover more" align="end" sideOffset={6} collisionPadding={8}>
          {finance && links.map((l) => <Popover.Close asChild key={l.to}><Link to={l.to}>{l.name}<span>{l.why}</span></Link></Popover.Close>)}
          {me.user.role !== 'CA' && <Popover.Close asChild><button className="more-item" onClick={() => ui.setCommandOpen(true)}>{t('go.search')}<span>{t('go.searchWhy')}</span></button></Popover.Close>}
          <Popover.Close asChild><Link to="/app/settings">{t('nav.settings')}<span>{t('go.settingsWhy')}</span></Link></Popover.Close>
          <div className="more-set">
            <span className="field-label">{t('go.language')}</span>
            <Seg label={t('go.language')} value={me.prefs.language_ui} options={LANGUAGES} onChange={(language_ui) => void setPref({ language_ui })} />
          </div>
          <div className="more-set">
            <span className="field-label">{t('go.look')}</span>
            <Seg label={t('go.look')} value={me.prefs.theme} onChange={(theme) => void setPref({ theme })}
              options={[{ value: 'day', label: t('go.day') }, { value: 'night', label: t('go.night') }, { value: 'lamp', label: t('go.lamp') }]} />
          </div>
        </Popover.Content>
      </Popover.Portal>
    </Popover.Root>
  )
}

function AlertsMenu() {
  const { data } = useAlerts()
  const navigate = useNavigate()
  const openParty = useUI((s) => s.openParty)
  const count = data?.count ?? 0
  const { t } = useTranslation()
  return (
    <Popover.Root>
      <Popover.Trigger className="top-btn" aria-label={t('shell.alertsAria', { count })}>
        <Bell size={24} />{count > 0 && <span className="badge-count">{count}</span>}
      </Popover.Trigger>
      <Popover.Portal>
        <Popover.Content className="popover" align="end" sideOffset={6}>
          <div className="h2" style={{ padding: '14px 16px 8px' }}>{t('shell.alerts')}</div>
          {count === 0 && <div className="small muted" style={{ padding: '0 16px 16px' }}>{t('shell.noAlerts')}</div>}
          {data?.alerts.map((a) => (
            <Popover.Close asChild key={a.id}>
              <button className="list-row" style={{ width: '100%', border: 0, borderTop: '1px solid var(--rule)', background: 'transparent', textAlign: 'left', padding: '10px 16px', cursor: 'pointer' }}
                onClick={() => (a.party_id ? openParty(a.party_id) : navigate(a.link))}>
                <span className="grow">{alertText(a, t)}</span>
              </button>
            </Popover.Close>
          ))}
        </Popover.Content>
      </Popover.Portal>
    </Popover.Root>
  )
}

function alertText(a: any, t: TFunction): ReactNode {
  switch (a.kind) {
    case 'BUFFER_BREACH':
      return a.shortfall_date
        ? <><Status tone="out">{t('alerts.shortfall')}</Status> {t('alerts.shortfallOn', { amount: rupees(a.shortfall_paise), date: dayDate(a.shortfall_date) })}</>
        : <><Status tone="attn">{t('alerts.buffer')}</Status> {t('alerts.bufferFalls', { date: dayDate(a.date) })}</>
    case 'OVERDUE':
      return <><Status tone="attn">{t('alerts.late', { days: a.days_overdue })}</Status> {t('alerts.owes', { party: a.party_name, amount: rupees(a.amount_paise), invoice: a.invoice })}</>
    case 'DUE_SOON':
      return <><Status tone="attn">{t('alerts.due', { date: shortDate(a.date) })}</Status> {t('alerts.payParty', { party: a.party_name, amount: rupees(a.amount_paise) })}</>
    case 'STOCK_SHORT':
      return <><Status tone="out">{t('alerts.short')}</Status> {a.material}{a.orders?.length ? t('alerts.forOrders', { orders: a.orders.join(', ') }) : ''}</>
    case 'RISK':
      return <><Status tone={a.severity === 'out' ? 'out' : 'attn'}>{t('alerts.risk')}</Status> {t('alerts.riskChance', { percent: Math.round(a.chance * 100) })}</>
    case 'BANK':
      return <Status tone={a.severity === 'out' ? 'out' : 'attn'}>{t(`bank.warn_${a.warning}`, { date: dayDate(a.date) })}</Status>
    default:
      return a.kind
  }
}

/** A scenario is a copy of one version of the books; any write makes it stale. */
function ScenarioGuard() {
  const scenario = useUI((s) => s.scenario)
  const setScenario = useUI((s) => s.setScenario)
  const r = useRun().data
  useEffect(() => {
    if (scenario && r && scenario.run.data_version !== r.data_version) setScenario(null)
  }, [scenario, r, setScenario])
  return null
}

function FinanceStatusBar() {
  const { t } = useTranslation()
  const scenario = useUI((s) => s.scenario)
  const run = useRun()
  const risk = useRisk()
  const r = run.data
  return (
    <footer className="statusbar" aria-label="Data source">
      {r ? (
        <>
          <span>{r.engine_version}</span><span className="sep">·</span>
          <span>schema {r.schema_version}</span><span className="sep">·</span>
          <span>last run {clock(r.created_at)}</span><span className="sep">·</span>
          <span>{r.event_count} events</span><span className="sep">·</span>
          <span>{scenario ? `scenario ${scenario.key}` : 'baseline'}</span><span className="sep">·</span>
          <span>{risk.data?.status === 'READY' ? `risk seed ${risk.data.seed} · ${risk.data.n_samples} samples` : `risk ${(risk.data?.status ?? 'loading').toLowerCase()}`}</span>
          <span className="sep">·</span>
          <span className={run.isError ? 'bad' : 'ok'}>API {run.isError ? 'error' : 'ok'}</span>
          {r.as_of && <span className="hide-mobile">· horizon {r.horizon_days}d to {shortDate(addHorizon(r.as_of, r.horizon_days))}</span>}
        </>
      ) : run.isError ? <span className="bad">{t('shell.engineUnreachable')}</span> : <span>{t('shell.engineLoading')}</span>}
    </footer>
  )
}

function addHorizon(asOf: string, days: number) {
  const d = new Date(asOf + 'T00:00:00Z')
  d.setUTCDate(d.getUTCDate() + days - 1)
  return d.toISOString().slice(0, 10)
}

export function useDayLabel() {
  const me = useMe().data
  return (iso: string) => (me ? `D${daysBetween(me.today, iso)}` : '')
}
