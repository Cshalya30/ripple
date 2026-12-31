import { Glyph } from '../components/Glyph'
import { Status } from '../components/ui'
import { rupees, shortDate } from '../lib/format'
import { useUI } from '../lib/store'
import type { Network, NetworkParty, RunPayload } from '../lib/types'
import { sortParties, type SortKey } from './NetworkView'

/** The chain on a phone: suppliers, your factory and buyers as signs down the page, joined by one wire. */
export function ChainList({ network, run, sort, drivers, businessName }: {
  network: Network; run: RunPayload; sort: SortKey; drivers: Record<string, number>; businessName: string
}) {
  const ui = useUI()
  const of = (kind: NetworkParty['kind']) => sortParties(network.parties.filter((p) => p.kind === kind), sort, drivers)
  const low = run.summary.lowest
  const sign = (p: NetworkParty) => {
    const buyer = p.kind === 'CUSTOMER'
    const tone = p.blocked ? 'bad' : p.late_orders.length || p.days_overdue > 0 ? 'slow' : ''
    return (
      <li key={p.id} className={tone}>
        <button type="button" className="chain-sign" onClick={() => ui.selectParty(p.id)}>
          <span className="chain-name">{p.name}</span>
          <span className="chain-state">{p.blocked ? <Status tone="out">Blocked</Status>
            : p.late_orders.length ? <Status tone="attn">{p.late_orders[0].order_id}, {p.late_orders[0].lateness_days} days late</Status>
              : p.days_overdue > 0 ? <Status tone="attn">{p.days_overdue} days late</Status>
                : p.next_event?.executed_date ? <Status tone="wait" glyph="CLOCK">{shortDate(p.next_event.executed_date)}</Status> : null}</span>
          <span className="chain-amt">{p.outstanding_paise ? rupees(buyer ? p.outstanding_paise : -p.outstanding_paise, { sign: buyer }) : '₹0'}</span>
        </button>
      </li>
    )
  }
  return (
    <div className="chain-list">
      <h3>You pay</h3>
      <ul>{of('SUPPLIER').map(sign)}</ul>
      <div className="chain-me">
        <span><Glyph name="SEAL" size={20} /> {businessName}</span>
        <b>{rupees(run.summary.opening_cash_paise)}</b>
        <small>can spend now{low ? ` · lowest ${rupees(low.net_paise)} on ${shortDate(low.date)}` : ''}</small>
      </div>
      <h3>Pays you</h3>
      <ul>{of('CUSTOMER').map(sign)}</ul>
    </div>
  )
}
