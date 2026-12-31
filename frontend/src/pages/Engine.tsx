import { ReactFlowProvider } from '@xyflow/react'
import '@xyflow/react/dist/base.css'
import '../styles/engine.css'
import '../styles/engine-land.css'
import { useEffect, useMemo, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useSearchParams } from 'react-router-dom'
import { Glyph, type GlyphName } from '../components/Glyph'
import { PlaceLoading } from '../components/Outside'
import { Flap, Flaps, Place  } from '../components/Place'
import { ErrorNote, Seg, SkeletonRows, Status } from '../components/ui'
import { Decisions } from '../engine/Decisions'
import { FlowView } from '../engine/FlowView'
import { EventTable, Inspector } from '../engine/Inspector'
import { ChainList } from '../engine/ChainList'
import { NetworkView, sortParties, type SortKey } from '../engine/NetworkView'
import { ScenarioBar } from '../engine/ScenarioBar'
import { ScenarioImpact } from '../engine/ScenarioImpact'
import { Timeline } from '../engine/Timeline'
import { errorText } from '../lib/api'
import { onDay } from '../lib/format'
import { useMe, useNetwork, useRisk, useRun } from '../lib/queries'
import { useUI, type EngineView } from '../lib/store'

const TYPE_LABEL: Record<string, string> = {
  CASH_RECEIPT: 'Receipts', SUPPLIER_PAYMENT: 'Supplier payments', INVENTORY_ARRIVAL: 'Arrivals', PRODUCTION_START: 'Production starts',
  PRODUCTION_COMPLETE: 'Completions', DELIVERY: 'Deliveries', OTHER_EXPENSE: 'Expenses', CREDIT_DRAWDOWN: 'Credit drawdown', CREDIT_REPAYMENT: 'Credit repayment',
}

const VIEWS = { network: 'f.chain', flow: 'f.days', decisions: 'f.decided' } as const

export default function Engine() {
  const ui = useUI()
  const me = useMe().data
  const baseline = useRun()
  const network = useNetwork()
  const risk = useRisk()
  const [sort, setSort] = useState<SortKey>('exposure')
  const [filter, setFilter] = useState('')
  const [typeFilter, setTypeFilter] = useState<string | null>(null)
  const { t: tr } = useTranslation()
  const [params] = useSearchParams()

  // A link can open one view, or the what-if panel.
  useEffect(() => {
    const view = params.get('view')
    if (view && view in VIEWS) ui.setEngineView(view as EngineView)
    if (params.get('what-if')) ui.setScenarioBarOpen(true)
  }, [params]) // eslint-disable-line react-hooks/exhaustive-deps

  // The canvas needs the width; Munim stays one keystroke (M) away.
  useEffect(() => { if (window.innerWidth < 1800) ui.setMunimOpen(false) }, []) // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (baseline.data && ui.day === 0 && baseline.data.summary.first_shortfall && !ui.scenario) ui.setDay(baseline.data.summary.first_shortfall.day)
    // Jump to the first issue once, on first open.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [baseline.data?.run_id])

  const run = ui.scenario?.run ?? baseline.data
  const drivers = useMemo(() => Object.fromEntries((risk.data?.drivers ?? []).map((d) => [d.party_id, d.share])), [risk.data])
  const fan = risk.data?.status === 'READY' && !ui.scenario && risk.data.snapshot_hash === baseline.data?.snapshot_hash ? risk.data.fan : undefined

  if (baseline.isLoading || !me) return <PlaceLoading />
  if (baseline.isError || !run) return <Place title={tr('f.days')}><ErrorNote text={`Could not load the forecast. ${errorText(baseline.error)}`} retry={() => baseline.refetch()} /></Place>

  const parties = network.data ? network.data.parties : []
  const q = filter.toLowerCase()
  const visibleParties = (kind: 'SUPPLIER' | 'CUSTOMER') => sortParties(parties.filter((p) => p.kind === kind && p.name.toLowerCase().includes(q)), sort, drivers)
  const types = Object.keys(TYPE_LABEL).filter((t) => run.events.some((e) => e.type === t))
  const narrow = window.innerWidth <= 760
  const showInspector = !!(ui.selectedEventId || ui.selectedPartyId)

  return (
    <Place bare className="engine-place" title={tr(VIEWS[ui.engineView])}
      flaps={<Flaps label={tr('f.days')}>{(Object.keys(VIEWS) as EngineView[]).map((v) => <Flap key={v} on={ui.engineView === v} onClick={() => ui.setEngineView(v)}>{tr(VIEWS[v])}</Flap>)}</Flaps>}>
      <div className={`leaf engine${showInspector ? '' : ' no-inspector'}${narrow && ui.engineView === 'network' ? ' chain' : ''}`}>
        <aside className="engine-palette" aria-label="Parties and events">
          <div style={{ padding: 10 }}>
            <input className="input" placeholder="Find a name" value={filter} onChange={(e) => setFilter(e.target.value)} aria-label="Filter parties" />
          </div>
          {(['SUPPLIER', 'CUSTOMER'] as const).map((kind) => (
            <div key={kind}>
              <div className="palette-group label">{kind === 'SUPPLIER' ? 'Suppliers' : 'Customers'} <span className="mono">{visibleParties(kind).length}</span></div>
              <div style={{ padding: '0 6px' }}>
                {visibleParties(kind).map((p) => (
                  <button key={p.id} className={`palette-item${ui.selectedPartyId === p.id ? ' active' : ''}`} onClick={() => ui.selectParty(ui.selectedPartyId === p.id ? null : p.id)}>
                    <Glyph name={kind} size={14} />
                    <span className="grow truncate">{p.name}</span>
                    {p.blocked ? <Status tone="out">Blocked</Status> : p.late_orders.length ? <span className="mono micro" style={{ color: 'var(--haldi)' }}>{p.late_orders[0].order_id}</span> : p.days_overdue > 0 ? <span className="mono micro" style={{ color: 'var(--haldi)' }}>{p.days_overdue}d</span> : null}
                  </button>
                ))}
              </div>
            </div>
          ))}
          <div className="palette-group label">Events <span className="mono">{run.event_count}</span></div>
          <div style={{ padding: '0 6px 16px' }}>
            {types.map((t) => {
              const list = run.events.filter((e) => e.type === t)
              const blocked = list.filter((e) => e.state === 'BLOCKED' || e.waits.some((w) => w.code.startsWith('INSUFFICIENT'))).length
              return (
                <div key={t}>
                  <button className={`palette-item${typeFilter === t ? ' active' : ''}`} onClick={() => setTypeFilter(typeFilter === t ? null : t)}>
                    <Glyph name={t as GlyphName} size={14} />
                    <span className="grow">{TYPE_LABEL[t]}</span>
                    <span className="mono micro">{list.length}{blocked ? <span style={{ color: 'var(--out)' }}> · {blocked}</span> : ''}</span>
                  </button>
                  {typeFilter === t && list.map((e) => (
                    <button key={e.id} className={`palette-item${ui.selectedEventId === e.id ? ' active' : ''}`} style={{ paddingLeft: 30 }}
                      onClick={() => { ui.selectEvent(e.id); if (ui.engineView === 'network') ui.setEngineView('flow') }}>
                      <span className="grow truncate">{e.label}</span>
                      <span className="mono micro">{e.executed_day !== null ? `${onDay(e.executed_day)}` : '·'}</span>
                    </button>
                  ))}
                </div>
              )
            })}
          </div>
        </aside>

        <div className="engine-bar">
          {ui.scenario ? (
            <>
              <span className="small truncate" style={{ maxWidth: 320 }}><span className="faint">What-if:</span> {ui.scenario.label}</span>
              <label className="check small" title="Mark everything this what-if moves, and where it was"><input type="checkbox" checked={ui.diff} onChange={(e) => ui.setDiff(e.target.checked)} /> Show changes</label>
              <button className="btn btn-sm btn-secondary" onClick={() => { ui.setPlaying(false); ui.setScenario(null) }}>Back to the plan</button>
            </>
          ) : (
            <span className="small muted">Your plan</span>
          )}
          <span className="spacer" />
          {ui.engineView === 'network' && (
            <select className="select" style={{ width: 'auto', minHeight: 44 }} value={sort} onChange={(e) => setSort(e.target.value as SortKey)} aria-label="Sort parties">
              <option value="exposure">Biggest first</option><option value="due">Next due first</option><option value="risk">Most risk first</option>
            </select>
          )}
          <button className="btn btn-sm btn-secondary" onClick={() => ui.setScenarioBarOpen(!ui.scenarioBarOpen)} aria-expanded={ui.scenarioBarOpen}>Try a what-if</button>
          {!(narrow && ui.engineView === 'network') && ui.engineView !== 'decisions' && <Seg label="Display" value={ui.tableView ? 'table' : 'graph'} onChange={(v) => ui.setTableView(v === 'table')}
            options={[{ value: 'graph', label: 'Graph' }, { value: 'table', label: 'Table' }]} />}
        </div>

        <div className={`engine-canvas${ui.engineView === 'network' && (narrow || !ui.tableView) ? ' land' : ''}`} style={{ display: 'flex', flexDirection: 'column' }}>
          {ui.scenarioBarOpen && <ScenarioBar run={baseline.data!} facilities={baseline.data!.facilities ?? []} />}
          {ui.scenario && baseline.data && !ui.tableView && ui.engineView !== 'network' && <ScenarioImpact baseline={baseline.data} />}
          <div style={{ flex: 1, minHeight: 0, position: 'relative' }}>
            {ui.engineView === 'network' && narrow ? (network.data ? <ChainList network={network.data} run={baseline.data!} sort={sort} drivers={drivers} businessName={me.business.name} /> : <SkeletonRows />)
              : ui.tableView && ui.engineView !== 'decisions' ? <EventTable run={run} />
              : ui.engineView === 'network' ? (
                network.data ? <ReactFlowProvider><NetworkView network={network.data} run={baseline.data!} sort={sort} drivers={drivers} businessName={me.business.name} /></ReactFlowProvider>
                  : network.isError ? <div className="page"><ErrorNote text={errorText(network.error)} /></div> : <div className="page"><SkeletonRows /></div>
              ) : ui.engineView === 'flow' ? (
                <ReactFlowProvider><FlowView run={run} baseline={ui.scenario ? baseline.data : null} /></ReactFlowProvider>
              ) : <Decisions stock={run.stock} />}
          </div>
        </div>

        {showInspector && (
          <aside className="engine-inspector" aria-label="Inspector">
            {(ui.selectedEventId || ui.selectedPartyId) && (
              <button className="icon-btn" style={{ float: 'right' }} aria-label="Close inspector" onClick={() => { ui.selectEvent(null) }}><Glyph name="CROSS" /></button>
            )}
            <Inspector run={run} network={network.data} drivers={drivers} />
          </aside>
        )}

        <div className="engine-timeline">
          <Timeline run={run} fan={fan} baseline={ui.scenario ? baseline.data : null} />
        </div>
      </div>
    </Place>
  )
}
