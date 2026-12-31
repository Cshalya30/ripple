import * as Popover from '@radix-ui/react-popover'
import { BellIcon as Bell, GearSixIcon as Gear, MicrophoneIcon as Mic, MoonIcon as Moon, SunIcon as Sun } from '@phosphor-icons/react'
import { motion } from 'motion/react'
import { useQueryClient } from '@tanstack/react-query'
import { useEffect, type ReactNode } from 'react'
import type { TFunction } from 'i18next'
import { useTranslation } from 'react-i18next'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { api } from '../lib/api'
import { LANGUAGES } from '../lib/languages'
import { homeFor, isFinance } from '../lib/roles'
import { clock, dayDate, rupees, shortDate } from '../lib/format'
import { useAlerts, useRun } from '../lib/queries'
import { useUI } from '../lib/store'
import type { Me, Prefs } from '../lib/types'
import { SPRING } from './kit'
import { CommandPalette } from './CommandPalette'
import { Logo } from './Glyph'
import { Composer } from './Composer'
import { MunimPanel } from './Munim'
import { PartyDrawer } from './PartyDrawer'
import { PaymentDialog } from './PaymentDialog'
import { VoiceCallDialog } from './VoiceCallDialog'
import { Seg, Status, Toasts } from './ui'

const MONEY = ['OWNER', 'ACCOUNTANT'], WORKS = [...MONEY, 'SUPERVISOR']
/** The bar on top. Each place also lights up for the screens that belong to it; `Everything` lists every feature with one line and a link. */
const PLACES = [
  { to: '/app/clients', label: 'ca.title', roles: ['CA'], also: [], dock: true },
  { to: '/app/today', label: 'go.today', roles: MONEY, also: [], dock: true },
  { to: '/app/khata', label: 'v.money', roles: MONEY, also: [], dock: true },
  { to: '/app/orders', label: 'v.orders', roles: WORKS, also: ['/app/inventory'], dock: ['SUPERVISOR'] },
  { to: '/app/book', label: 'b.ahead', roles: MONEY, also: ['/app/engine'], dock: true },
  { to: '/app/bank', label: 'v.bank', roles: MONEY, also: [], dock: true },
  { to: '/app/import', label: 'v.records', roles: MONEY, also: ['/setup'], dock: false },
  { to: '/app/ask', label: 'v.ask', roles: WORKS, also: [], dock: ['SUPERVISOR'], bar: false },
  { to: '/app/everything', label: 'v.everything', roles: WORKS, also: [], dock: true },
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

  useEffect(() => { window.scrollTo(0, 0) }, [location.pathname])

  const mine = PLACES.filter((p) => (p.roles as readonly string[]).includes(me.user.role))
  const here = (p: (typeof PLACES)[number]) => ([p.to, ...p.also].some((path) => location.pathname.startsWith(path)) ? 'page' as const : undefined)
  return (
    <div className={`app${engineRoute ? ' engine-route' : ''}`}>
      <a className="sr-only" href="#main">{t('v.skip')}</a>
      <header className="topbar">
        <Link className="logo" to={homeFor(me.user.role)} aria-label={t('shell.homeAria')}><Logo /></Link>
        <nav className="places" aria-label={t('shell.mainAria')}>
          {mine.filter((p) => !('bar' in p)).map((p) => <Link key={p.to} to={p.to} aria-current={here(p)}>{here(p) && <motion.i className="plate" layoutId="place" transition={SPRING} aria-hidden="true" />}<span>{t(p.label)}</span></Link>)}
        </nav>
        <span className="spacer" />
        {ui.scenario && (
          <span className="scenario-chip" role="status">
            <span className="truncate hide-mobile" style={{ maxWidth: 260 }}>{t('shell.scenario', { label: ui.scenario.label })}</span>
            <button onClick={() => ui.setScenario(null)}>{t('shell.exit')}</button>
          </span>
        )}
        {!ca && !askRoute && <button className="ask-pill" onClick={() => ui.setMunimOpen(!ui.munimOpen)} aria-expanded={ui.munimOpen}><span>{t('v.askLong')}</span><i aria-hidden="true"><Mic size={18} /></i></button>}
        {(ca || askRoute) && <span style={{ marginLeft: 'auto' }} />}
        {finance && <AlertsMenu />}
        <Light me={me} />
        <More me={me} />
      </header>

      <main className={`main${engineRoute ? ' density-instrument' : ''}`} id="main">{children}</main>
      <nav className="dock" aria-label={t('v.dock')}>
        {mine.filter((p) => p.dock === true || (Array.isArray(p.dock) && (p.dock as readonly string[]).includes(me.user.role))).map((p) => <Link key={p.to} to={p.to} aria-current={here(p)}><span>{t(p.to === '/app/everything' ? 'v.all' : p.label)}</span></Link>)}
      </nav>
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

function usePref() {
  const { t } = useTranslation()
  const qc = useQueryClient()
  const toast = useUI((s) => s.toast)
  return async (patch: Partial<Prefs>) => { try { qc.setQueryData(['me'], await api.put<Me>('/me/prefs', patch)) } catch { toast(t('go.notSaved')) } }
}

/** Light or dark in one tap. The third look, Warm, is in the settings beside it. */
function Light({ me }: { me: Me }) {
  const { t } = useTranslation()
  const setPref = usePref()
  const day = me.prefs.theme === 'day'
  return <button className="top-btn" aria-label={t(day ? 'b.dark' : 'b.light')} title={t(day ? 'b.dark' : 'b.light')} onClick={() => void setPref({ theme: day ? 'night' : 'day' })}><span className="lit" key={me.prefs.theme}>{day ? <Moon size={22} /> : <Sun size={22} />}</span></button>
}

/** The two choices people change most, language and colours, then everything else about the account. */
function More({ me }: { me: Me }) {
  const { t } = useTranslation()
  const ui = useUI()
  const setPref = usePref()
  return (
    <Popover.Root>
      <Popover.Trigger className="top-btn" aria-label={t('nav.settings')}><Gear size={24} /></Popover.Trigger>
      <Popover.Portal>
        <Popover.Content className="popover more" align="end" sideOffset={6} collisionPadding={8}>
          <div className="more-who"><strong>{me.business.name}</strong><span>{dayDate(me.today)}</span></div>
          <div className="more-set">
            <span className="field-label">{t('go.language')}</span>
            <Seg label={t('go.language')} value={me.prefs.language_ui} options={LANGUAGES} onChange={(language_ui) => void setPref({ language_ui })} />
          </div>
          <div className="more-set">
            <span className="field-label">{t('go.look')}</span>
            <Seg label={t('go.look')} value={me.prefs.theme} onChange={(theme) => void setPref({ theme })}
              options={[{ value: 'day', label: t('go.day') }, { value: 'night', label: t('go.night') }, { value: 'lamp', label: t('go.lamp') }]} />
          </div>
          {me.user.role !== 'CA' && <Popover.Close asChild><button className="more-item" onClick={() => ui.setCommandOpen(true)}>{t('go.search')}<span>{t('go.searchWhy')}</span></button></Popover.Close>}
          <Popover.Close asChild><Link to="/app/settings">{t('nav.settings')}<span>{t('go.settingsWhy')}</span></Link></Popover.Close>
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
      <Popover.Trigger id="alerts-button" className="top-btn" aria-label={t('shell.alertsAria', { count })}>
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
  const r = run.data
  return (
    <footer className="statusbar">
      {r ? (
        <>
          <span>{t('go.worked', { time: clock(r.created_at).slice(0, 5) })}</span>
          {r.as_of && <><span className="sep">·</span><span>{t('go.untilDay', { date: shortDate(addHorizon(r.as_of, r.horizon_days)) })}</span></>}
          {scenario && <><span className="sep">·</span><span>{t('shell.scenario', { label: scenario.label })}</span></>}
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
