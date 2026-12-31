/// <reference types="vite/client" />
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it, vi } from 'vitest'
import { Answers } from './components/Answers'
import { setToday } from './lib/format'
import './lib/i18n'
import Bank, { pickDays } from './pages/Bank'
import { Book } from './pages/Book'
import { Today } from './pages/Today'

// The screens must say what the server found: the right label on the right line, one buyer to chase, and no fix that is not one.
const L = 100_000_00
const day = (n: number, room: number) => ({ day: n, date: `2027-01-${String(14 + n).padStart(2, '0')}`, room_paise: room, used_paise: 40 * L - room, limit_paise: 40 * L, cash_paise: 0, unpaid_dues_paise: 0, net_paise: room })
const usual = [day(0, 334_000_00), day(4, -139_550_00), day(6, 70_450_00)]
const onTime = [day(0, 334_000_00), day(4, 5_450_00), day(6, 215_450_00)]
const account = { label: 'Cash credit', kind: 'CC', sanctioned_limit_paise: 40 * L, usable_limit_paise: 40 * L, drawing_power_paise: 42 * L, used_paise: 36_66_000_00, room_paise: 334_000_00, annual_rate_bps: 1100, warnings: [], statement: { as_of: '2026-12-31' } }
const bank = { account, forecast: { first_day_over: { day: 4, date: '2027-01-18', over_paise: 139_550_00 } }, days: usual, days_on_time: onTime, defaults: {}, run: {} }
const series = usual.map(({ day: d, date, room_paise, used_paise }) => ({ day: d, date, room_paise, used_paise }))
const trial = { enough: true, lowest: { date: '2027-01-18', room_paise: 0 }, still_over: null, later_break: null, series }
const answers = {
  has_bank: true, usable_limit_paise: 40 * L, check_days: 30, checked_until: '2027-02-17', run: {}, state: 'OVER', over: { day: 4, date: '2027-01-18', over_paise: 139_550_00 },
  worst: { date: '2027-01-18', over_paise: 139_550_00 }, none_enough: false, nothing: trial, overdue: [{ invoice_id: 'd', party_name: 'Buyer D', amount_paise: 120_000_00, enough: false }],
  answers: {
    cash: { ...trial, kind: 'CASH', amount_paise: 139_550_00, by: '2027-01-18', give_back: null },
    chase: { ...trial, kind: 'CHASE', amount_paise: 145_000_00, by: '2027-01-18', bills: [{ event_id: 'e', invoice_id: 'a', invoice_number: 'INV-0231', party_id: 'pa', party_name: 'Buyer A', amount_paise: 145_000_00, due_date: '2027-01-15', expected_date: null, days_late: 12, not_due_yet: false }] },
    hold: { ...trial, kind: 'HOLD', purchase: { record_id: 'r', event_id: 'x', number: 'PO-0457', party_id: 's', party_name: 'Steel supplier', what: 'Steel round bar 40 mm', amount_paise: 320_000_00, from: '2027-01-18', to: '2027-01-20', moves: 'PAYMENT', days: 2, orders: [], money_in: [{ party_name: 'Buyer B', amount_paise: 210_000_00, date: '2027-01-20' }] } },
  },
}
const today = {
  date: '2027-01-14', summary: {}, week: [], changes: null, guard: null, run: { created_at: '2027-01-14T10:00:00Z' }, position: { customers_owing: 4, suppliers_owed: 2, to_receive_paise: 1, to_pay_paise: 1 },
  do_today: [
    { kind: 'CHASE', for_limit: true, need_by: '2027-01-18', due_date: '2027-01-15', party_id: 'pa', party_name: 'Buyer A', invoice_id: 'a', invoice_number: 'INV-0231', amount_paise: 145_000_00, days_overdue: 0, risk_share: 0.9, enough: true },
    { kind: 'CHASE', for_limit: false, need_by: null, due_date: '2026-10-18', party_id: 'pd', party_name: 'Buyer D', invoice_id: 'd', invoice_number: 'INV-0172', amount_paise: 120_000_00, days_overdue: 88, risk_share: 0.1, enough: false },
  ],
}
const fix = (id: string, title: string, enough: boolean) => ({ fix: { id, title, summary: '', cost_paise: 0, cost_label: '', message: null }, enough, checked_until: '2027-02-13', dip_after_paise: enough ? 1 : -1, first_shortfall_after: null, changed_events: [], snapshot_edits: [], late_orders_after: [] })
const book = {
  position: { net_paise: 0, cash_now_paise: 0, to_receive_paise: 0, to_pay_paise: 0, bank_used_paise: 0, pending_cheques: { count: 0 }, materials_on_the_way: { value_paise: 0, count: 0 }, goods_to_deliver: { value_paise: 0, count: 0 } },
  series: usual, why: [], run: { snapshot_hash: 'h' }, summary: { buffer_paise: 0, horizon_days: 90, first_shortfall: { day: 4, date: '2027-01-18', shortfall_paise: -139_550_00 } },
}
const me = { user: { role: 'OWNER' }, today: '2027-01-14', prefs: {} }

// React 18 warns about layout effects when it renders to text; nothing here depends on them.
vi.spyOn(console, 'error').mockImplementation((message, ...rest) => { if (!String(message).includes('useLayoutEffect')) console.warn(message, ...rest) })

function show(node: React.ReactNode) {
  setToday('2027-01-14')
  const client = new QueryClient({ defaultOptions: { queries: { staleTime: Infinity } } })
  for (const [key, data] of Object.entries({ me, bank, answers, today, book, fixes: { fixes: [fix('1', 'Works', true), fix('2', 'Deposit', false)], baseline_risk: null } })) client.setQueryData([key], data)
  for (const key of ['sales-orders', 'purchase-orders']) client.setQueryData([key], { orders: [] })
  client.setQueryData(['party', 'pa'], { history: [] })
  const html = renderToStaticMarkup(<QueryClientProvider client={client}><MemoryRouter>{node}</MemoryRouter></QueryClientProvider>)
  return html.replace(/<style.*?<\/style>/gs, '').replace(/<[^>]+>/g, ' ').replace(/&#x27;/g, "'").replace(/[\s\u00a0]+/g, ' ')
}

describe('bank chart', () => {
  it('puts the on-time heading only on the on-time days', () => {
    expect(pickDays(bank as any, true)).toEqual({ heading: 'bank.daily', days: onTime })
    expect(pickDays(bank as any, false)).toEqual({ heading: 'bank.dailyUsual', days: usual })
    expect(pickDays({ days: usual as any, days_on_time: null }, false).heading).toBe('bank.daily')
  })
  it('says ₹5,450 is left on 18 January when every bill is paid on time', () => {
    const text = show(<Bank />)
    expect(text).toContain('Each day, if buyers pay as late as they usually do')
    expect(text).not.toContain('Each day, if every bill is paid on time')
    expect(text).toContain('If every bill is paid on time, the limit holds. The tightest day is Monday 18 January, with ₹5,450 left.')
  })
})

describe('who to chase', () => {
  it('names Buyer A for the limit and keeps Buyer D apart', () => {
    const text = show(<Today />)
    expect(text).toContain('Get ₹1,45,000 from Buyer A by Monday 18 January.')
    expect(text).toMatch(/1 (Chase|Remind) Buyer A ₹1,45,000 Due 15 Jan\. You need it by 18 Jan\./)
    expect(text).toMatch(/Buyer D ₹1,20,000 Overdue, but not enough on its own · 88 days overdue/)
  })
})

describe('hold', () => {
  it('says why waiting works', () => {
    expect(show(<Answers />)).toContain('₹2,10,000 comes in on 20 January.')
  })
})

describe('ways to fix it', () => {
  it('keeps a fix that is not enough out of the list that is', () => {
    const text = show(<Book me={me as any} />)
    const [works, helps] = text.split('Helps, but not enough')
    expect(works).toContain('Each of these is enough on its own')
    expect(works).toContain('Works')
    expect(works).not.toContain('Deposit')
    expect(helps).toContain('Deposit')
  })
})

describe('plain words', () => {
  const sources = import.meta.glob<string>(['./**/*.ts', './**/*.tsx', '!./**/*.test.*', '!./lib/types.ts'], { query: '?raw', import: 'default', eager: true })
  it('shows no day numbers and no developer words', () => {
    const bad = /\bD\$?\{|\bP(10|50|90)\b|risk seed|\bschema [{$]|engine_version|\b[Tt]he engine\b|[Rr]isk engine|Mahalakshmi/
    expect(Object.keys(sources).length).toBeGreaterThan(40)
    const found = Object.entries(sources).flatMap(([path, text]) => text.split('\n')
      .map((line, i) => ({ at: `${path}:${i + 1}`, line: line.replace(/\/\*.*?\*\//g, '').replace(/\/\/ .*$/, '') }))
      .filter(({ line }) => !/^\s*\*/.test(line) && bad.test(line)).map(({ at, line }) => `${at} ${line.trim().slice(0, 90)}`))
    expect(found).toEqual([])
  })
})
