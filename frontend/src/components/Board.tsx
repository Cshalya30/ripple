import { ChatTextIcon, PauseIcon, PlayIcon } from '@phosphor-icons/react'
import { AnimatePresence, motion } from 'motion/react'
import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from 'react'
import { useTranslation } from 'react-i18next'
import { Link, useNavigate } from 'react-router-dom'
import { api, errorText } from '../lib/api'
import { dayDate, longDate, parseISO, rupees, shortDate, weekday } from '../lib/format'
import { useBank, useBook, useParties, useParty, usePurchaseOrders, useSalesOrders, useWrite } from '../lib/queries'
import { useUI } from '../lib/store'
import type { AnswersData, LateOrder } from '../lib/types'
import { verdict, WAYS, type Way } from './Answers'
import { EASE, Hold, Money, SPRING, Swap, useCalm } from './kit'
import { Live, type DayRoom } from './Live'
import { ErrorNote } from './ui'

type Over = Extract<AnswersData, { state: 'OVER' }>
interface Box { x: number; y: number; w: number; h: number }
const GAP = 5 // between two lines of a wire
/** Two weeks, or longer when the short day is further off: the chart always reaches past it. */
const reach = (over: Over | null) => Math.max(16, Math.min(60, (over?.over.day ?? 0) + 5))
/** What one line of a wire stands for: a round amount that keeps the biggest bill under 14 lines. */
const unitFor = (most: number) => [1, 2, 5, 10, 25, 50, 100, 200, 500, 1000, 2500, 5000, 10000].map((k) => k * 100_000).find((u) => most / u <= 13) ?? 10 ** 10

/** Order `id` in one of the runs: 0 on time, a number of days late, or null when it does not leave at all. */
const lateness = (list: LateOrder[] | undefined, id: string | undefined): number | null => {
  const found = list?.find((o) => o.order_id === id)
  return found ? found.days : 0
}

/** Today: who pays you, your bank, what you buy and what you promised, as parts on one sheet with the money drawn between them. */
export function Board({ data, way, onWay, children }: { data: AnswersData; way: Way | null; onWay: (way: Way) => void; children: ReactNode }) {
  const { t } = useTranslation()
  const ui = useUI()
  const calm = useCalm()
  const bank = useBank().data
  const book = useBook().data
  const sales = useSalesOrders().data?.orders ?? []
  const purchases = usePurchaseOrders().data?.orders ?? []
  const buyers = useParties('CUSTOMER').data?.parties ?? []
  const [run, setRun] = useState(true)
  const [at, setAt] = useState<number | null>(null)

  const over = data.state === 'OVER' ? data : null
  const chosen = over && way ? over.answers[way] : null
  const plan = chosen?.series
  const short = reach(over)
  const nothing: DayRoom[] = (over?.nothing.series ?? bank?.days ?? book?.series ?? []).map((p) => ({ date: p.date, room: (p.room_paise ?? ('net_paise' in p ? p.net_paise : 0)) as number }))
  const days = plan ? plan.map((p) => ({ date: p.date, room: p.room_paise })) : nothing
  const ranges = [short, ...[45, nothing.length].filter((n) => n > short + 6 && n <= nothing.length)].filter((n, i, all) => all.indexOf(n) === i)
  const [range, setRange] = useState(short)
  const start = nothing[0]?.date ?? data.checked_until

  // the whole time that was checked, not only what the chart shows
  const low = days.reduce((m, d) => (d.room < m.room ? d : m), days[0] ?? { date: start, room: 0 })
  const first = chosen ? chosen.still_over : over ? over.over : null
  const bad = !!first
  const amount = first ? first.over_paise : chosen?.lowest?.room_paise ?? (data.state === 'CLEAR' ? data.lowest.room_paise : low.room)
  const when = first ? first.date : chosen?.lowest?.date ?? (data.state === 'CLEAR' ? data.lowest.date : low.date)

  // one purchase and one order to show: the ones in the answers first, else the next ones due
  const held = over?.answers.hold.purchase ?? null
  const nextBuy = purchases.filter((p) => p.payment_due || p.forecast_payment).sort((a, b) => String(a.payment_due ?? a.forecast_payment).localeCompare(String(b.payment_due ?? b.forecast_payment)))[0]
  const buy = held ? { name: held.what, number: held.number, who: held.party_name, amount: held.amount_paise, date: way === 'hold' ? held.to : held.from }
    : nextBuy ? { name: nextBuy.material as string, number: nextBuy.number as string, who: nextBuy.supplier as string, amount: nextBuy.value_paise as number, date: (nextBuy.payment_due ?? nextBuy.forecast_payment) as string } : null
  const open = sales.filter((o) => o.promised_date && o.stage !== 'DELIVERED' && o.stage !== 'PAID').sort((a, b) => a.promised_date.localeCompare(b.promised_date))
  const order = open.find((o) => over?.nothing.late_orders?.some((l) => l.order_id === o.number)) ?? open[0]
  const lateNothing = over ? lateness(over.nothing.late_orders, order?.number) : (order?.forecast_lateness_days ?? 0)
  const lateNow = chosen ? lateness(chosen.late_orders, order?.number) : lateNothing
  const bill = over?.answers.chase.bills[0]
  const biggest = [...buyers].sort((a, b) => b.outstanding_paise - a.outstanding_paise)[0]
  const buyer = bill ? { id: bill.party_id, name: bill.party_name, amount: bill.amount_paise, due: bill.due_date }
    : biggest && biggest.outstanding_paise > 0 ? { id: biggest.id as string, name: biggest.name as string, amount: biggest.outstanding_paise as number, due: biggest.oldest_due as string | null } : null
  const history = useParty(buyer?.id ?? null).data?.history ?? []
  const paid = history.filter((h) => h.direction === 'IN' && h.days_late !== null).slice(0, 6).reverse()

  const dayCount = (n: number) => t('common.days', { count: n })
  const chased = way === 'chase' && !!bill
  const slow = !!bill?.days_late && !chased
  const most = Math.max(buyer?.amount ?? 0, buy?.amount ?? 0, 1), unit = unitFor(most)
  const lines = (paise: number) => Math.max(1, Math.min(14, Math.round(paise / unit)))
  const nBuyer = lines(buyer?.amount ?? 0), nBuy = lines(buy?.amount ?? 0)
  const covered = !bad || !buy || !held ? nBuy : Math.max(0, Math.min(nBuy - 1, Math.floor((buy.amount - first!.over_paise) / unit)))
  const waits = bad && !!held
  const orderLate = lateNow !== 0

  const root = useRef<HTMLDivElement>(null)
  const parts = [buyer && 'kel', 'bank', buy && 'steel', order && 'order'].filter(Boolean).join()
  const b = useBoxes(root, parts)
  const wires = (light: boolean) => <>
    {b.kel && b.bank && <Wire light={light} a={b.kel} b={b.bank} n={nBuyer} lit={slow ? 0 : nBuyer} i={0} />}
    {b.bank && b.steel && <Wire light={light} a={b.bank} b={b.steel} n={nBuy} lit={covered} i={1} />}
    {b.steel && b.order && <Wire light={light} a={b.steel} b={b.order} n={8} lit={orderLate ? 0 : 8} i={2} />}
  </>
  const sheet = over?.has_bank ?? !!bank?.account
  return (
    <div className={`board stage${run && !calm ? ' flow' : ''}`} ref={root}>
      <svg className="wires" aria-hidden="true">{wires(false)}</svg>
      <div className="lights" aria-hidden="true">{wires(true)}</div>

      <div className="say stage-top">
        <h1 className={bad ? 'bad' : ''}><Phrase text={t(bad ? 'b.short' : 'b.left')} amount={amount} id={bad ? 'o' : 'l'} /></h1>
        <p><Swap id={`${bad}${when}`}>{t(bad ? (sheet ? 'b.shortOn' : 'b.shortCash') : 'b.leftOn', { day: longDate(when) })}</Swap></p>
      </div>
      <div className="legend"><i /><span>{t('b.line', { amount: rupees(unit) })}</span>
        {!calm && <button onClick={() => setRun(!run)}>{run ? <PauseIcon size={16} weight="fill" /> : <PlayIcon size={16} weight="fill" />}{t(run ? 'b.pause' : 'b.play')}</button>}</div>

      {buyer && <Node n="kel" late={slow} i={0} onClick={() => ui.openParty(buyer.id)}>
        <h2>{buyer.name}</h2>
        <span className="v"><Swap id={`${way}${slow}`}>{chased ? t('v.byDay', { date: shortDate(over!.answers.chase.by) }) : bill?.days_late ? t('b.likelyLate', { days: dayCount(bill.days_late) }) : rupees(buyer.amount)}</Swap></span>
        <span className="s">{bill && `${rupees(buyer.amount)}, `}{buyer.due && t('v.dueOn', { date: shortDate(buyer.due) })}</span>
        {paid.length > 0 && <>
          <span className="ticks" role="img" aria-label={`${t('b.lateLast', { count: paid.length })}: ${paid.map((p) => Math.max(0, p.days_late!)).join(', ')}`}>{paid.map((p, r) => (
            <span className="tr" key={p.id}>{Array.from({ length: 14 }, (_, c) => <motion.i key={c} className={c < p.days_late! ? 'on' : ''} initial={{ scaleY: calm ? 1 : 0 }} animate={{ scaleY: 1 }} transition={{ duration: 0.3, delay: calm ? 0 : 0.15 + (c + r * 1.6) * 0.016, ease: EASE }} />)}<b>{Math.max(0, p.days_late!)}</b></span>
          ))}</span>
          <span className="s">{t('b.lateLast', { count: paid.length })}</span>
        </>}
      </Node>}

      <section data-n="bank" className="node bank"><i className="corner" />
        {days.length > 1 && <Live days={days} base={plan ? nothing : undefined} limit={sheet} title={t(sheet ? 'v.bank' : 'common.cashNow')} ranges={ranges} range={range} setRange={setRange} at={at} setAt={setAt}
          coming={bill && bill.expected_date ? { who: bill.party_name, amount: bill.amount_paise, due: bill.due_date, day: chased ? over!.answers.chase.by : bill.expected_date, late: slow } : undefined} />}
      </section>

      {buy && <Node n="steel" late={waits} i={1} to="/app/orders?tab=purchase">
        <Bars lit={Math.round((covered / nBuy) * 13)} metal={/\b(bar|bars|rod|rods|steel|pipe|wire)\b/i.test(buy.name ?? '')} />
        <h2>{buy.name ?? buy.who}</h2>
        <span className="v"><Swap id={buy.date}>{t('v.payOn', { date: shortDate(buy.date) })}</Swap></span><span className="s">{rupees(buy.amount)}, {buy.who}</span>
      </Node>}

      {order && <Node n="order" late={orderLate} i={2} to="/app/orders">
        <span className="road"><motion.span style={{ display: 'block' }} initial={false} animate={{ x: orderLate ? 60 : 0 }} transition={calm ? { duration: 0 } : { type: 'spring', stiffness: 90, damping: 17, delay: 0.26 }}><Truck /></motion.span>
          <span className="rule">{Array.from({ length: 23 }, (_, i) => <i key={i} className={i === 7 ? 'due' : ''} />)}</span>
          <span className="rl"><span>{shortDate(order.promised_date)}</span>{orderLate && lateNow !== null && <span>{shortDate(addTo(order.promised_date, lateNow))}</span>}</span></span>
        <h2>{t('v.pieces', { what: order.product, count: order.qty.toLocaleString('en-IN') })}</h2>
        <span className="v"><Swap id={String(lateNow)}>{lateNow === null ? t('v.notLeave') : lateNow > 0 ? t('v.late', { days: dayCount(lateNow) }) : t('v.onTime')}</Swap></span><span className="s">{order.number}, {order.customer}</span>
      </Node>}

      <Lamp data={data} way={way} onWay={onWay} days={days} bad={bad} amount={amount} when={when} at={at} pick={(i) => { setRange(short); setAt(at === i ? null : i) }} />
      <div className="tray">{children}</div>
    </div>
  )
}

const addTo = (iso: string, days: number) => { const d = parseISO(iso); d.setUTCDate(d.getUTCDate() + days); return d.toISOString().slice(0, 10) }

/** "₹1,39,550 short": the amount counts, the word changes in place, in whatever order the language puts them. */
function Phrase({ text, amount, id }: { text: string; amount: number; id: string }) {
  const [before, after] = text.split('#')
  return <>{before.trim() && <Swap id={id}>{before.trim()}</Swap>}<span><Money paise={amount} /></span>{after?.trim() && <Swap id={id}>{after.trim()}</Swap>}</>
}

/** Where each part stands, so the wires can reach it. */
function useBoxes(root: React.RefObject<HTMLDivElement | null>, parts: string) {
  const [boxes, setBoxes] = useState<Record<string, Box>>({})
  useLayoutEffect(() => {
    const el = root.current!
    const measure = () => {
      const r = el.getBoundingClientRect(), next: Record<string, Box> = {}
      el.querySelectorAll<HTMLElement>('[data-n]').forEach((e) => { const q = e.getBoundingClientRect(); next[e.dataset.n!] = { x: q.left - r.left, y: q.top - r.top, w: q.width, h: q.height } })
      setBoxes(next)
    }
    measure()
    const watch = new ResizeObserver(measure)
    watch.observe(el)
    el.querySelectorAll('[data-n]').forEach((e) => watch.observe(e))
    return () => watch.disconnect()
  }, [root, parts])
  return boxes
}

function Node({ n, late, i, children, to, onClick }: { n: string; late: boolean; i: number; children: ReactNode; to?: string; onClick?: () => void }) {
  const first = useRef(true)
  useEffect(() => { first.current = false }, [])
  const inside = <><i className="corner" /><AnimatePresence>{!first.current && <motion.i key={String(late)} className="flash" initial={{ opacity: 0.9 }} animate={{ opacity: 0 }} transition={{ duration: 0.7, delay: i * 0.13, ease: 'easeOut' }} />}</AnimatePresence>{children}</>
  const own = { 'data-n': n, className: `node ${n}${late ? ' late' : ''}`, style: { transitionDelay: `${i * 0.13}s` } }
  return to ? <Link {...own} to={to}>{inside}</Link> : <button {...own} onClick={onClick}>{inside}</button>
}

/** Lines leave one part and arrive at the next: sideways on a laptop, downwards on a phone. A broken line is money that is not there. */
function Wire({ a, b, n, lit, i, light }: { light: boolean; a: Box; b: Box; n: number; lit: number; i: number }) {
  const side = b.x >= a.x + a.w - 4, span = (n - 1) * GAP
  const paths = Array.from({ length: n }, (_, k) => {
    const o = k * GAP - span / 2
    if (side) {
      const x1 = a.x + a.w, x2 = b.x, y1 = a.y + a.h * 0.5 + o, y2 = b.y + b.h * 0.5 + o, m = (x1 + x2) / 2 + (y2 > y1 ? -o : o) * 0.55
      return `M${x1} ${y1}C${m} ${y1} ${m} ${y2} ${x2} ${y2}`
    }
    const x = Math.max(a.x, b.x) + Math.min(a.w, b.w) / 2 + o
    return `M${x} ${a.y + a.h}V${b.y}`
  })
  if (light) return <>{paths.map((q, k) => k < lit && k % 2 === 0 && <i key={k} className="run" style={{ offsetPath: `path('${q}')`, animationDelay: `${-((k * 37) % 23) / 10}s` }} />)}</>
  return <g>{paths.map((q, k) => <path key={k} d={q} className={`w ${k < lit ? 'on' : 'off'}`} style={{ transitionDelay: `${i * 0.13 + k * 0.012}s` }} />)}</g>
}

/** The one part that glows, because it is where the choice is made. Every figure in it is a forecast run on the server. */
function Lamp({ data, way, onWay, days, bad, amount, when, at, pick }: { data: AnswersData; way: Way | null; onWay: (way: Way) => void; days: DayRoom[]; bad: boolean; amount: number; when: string; at: number | null; pick: (i: number) => void }) {
  const { t, i18n } = useTranslation()
  const over = data.state === 'OVER' ? data : null
  const letter = (iso: string) => (i18n.language.startsWith('en') ? weekday(iso).slice(0, 2) : new Intl.DateTimeFormat(i18n.language, { weekday: 'narrow', timeZone: 'UTC' }).format(parseISO(iso)))
  return (
    <aside className={`lamp way-card${bad ? '' : ' ok'}`} data-w={way ?? (over ? 'none' : 'clear')} aria-label={t(over ? 'v.ways' : 'v.calm')}>
      <i className="heat" /><i className="cool" /><i className="grain" />
      <div className="lin">
        <h2>{over ? t('b.pick') : t('v.calm')}</h2>
        <p className="big"><Money paise={amount} /> <small>{t(bad ? 'b.shortOnDay' : 'b.leftOnDay', { date: shortDate(when) })}</small></p>
        <div className="cal" role="group" aria-label={t('v.each')}>{days.slice(0, 16).map((d, i) => (
          <button key={d.date} className={`${d.room < 0 ? 'no' : ''}${at === i ? ' at' : ''}`} aria-pressed={at === i} onClick={() => pick(i)}
            aria-label={`${dayDate(d.date)}: ${d.room < 0 ? t('v.over', { over: rupees(-d.room) }) : t('v.roomLeft', { room: rupees(d.room) })}`}><span>{letter(d.date)}</span><b>{Number(d.date.slice(8))}</b><Mark ok={d.room >= 0} i={i} /></button>
        ))}</div>
        {over && <div className="wys" role="radiogroup" aria-label={t('v.ways')}>{WAYS.map((w) => {
          const a = over.answers[w], on = way === w
          return (
            <button key={w} className="way-pick" data-way={w} role="radio" aria-checked={on} onClick={() => onWay(w)}>
              {on && <motion.i layoutId="way" layoutDependency={way} className="wp" transition={SPRING} />}
              <b>{t(w === 'hold' ? 'b.later' : `b.${w}`, { party: over.answers.chase.bills[0]?.party_name ?? '' })}</b>
              <span><em>{!a.series ? t('b.cannot') : !a.enough || !a.lowest ? t('answers.notEnough') : a.lowest.room_paise === 0 ? t('b.exact') : t('v.roomLeft', { room: rupees(a.lowest.room_paise) })}</em>{a.series && <u>{a.kind === 'HOLD' ? a.purchase && t('v.payOn', { date: shortDate(a.purchase.to) }) : `${rupees(a.amount_paise)}, ${shortDate(a.by)}`}</u>}</span>
            </button>
          )
        })}</div>}
        <div className="then">{over ? <Then key={way ?? 'none'} data={over} way={way} /> : <><p>{t(data.has_bank ? 'answers.clear' : 'answers.clearCash', { date: longDate(data.checked_until) })}</p><Link className="go" to="/app/book">{t('v.see90')}</Link></>}</div>
      </div>
    </aside>
  )
}

/** What the picked way does, and the one button that starts it. */
function Then({ data, way }: { data: Over; way: Way | null }) {
  const { t } = useTranslation()
  const ui = useUI()
  const navigate = useNavigate()
  const move = useWrite(({ id, to }: { id: string; to: string }) => api.post(`/purchase-orders/${encodeURIComponent(id)}/move`, { to }))
  if (!way) return <p>{t('b.why')}</p>
  const a = data.answers[way], { cash, chase, hold } = data.answers, bill = chase.bills[0], p = hold.purchase
  const slip = (a.late_orders ?? [])[0]
  const rows: [string, string][] = way === 'chase' ? bill ? [[t('v.bill', { bill: bill.invoice_number }), rupees(chase.amount_paise)], [t('v.due', { date: shortDate(bill.due_date) }), bill.expected_date ? t('v.likelyOn', { date: shortDate(bill.expected_date) }) : '']] : []
    : way === 'cash' ? [[t('v.byDay', { date: longDate(cash.by) }), rupees(cash.amount_paise)], ...(cash.give_back ? [[t('v.giveBack', { date: longDate(cash.give_back) }), ''] as [string, string]] : [])]
      : p ? [[p.number, rupees(p.amount_paise)], [t('v.not', { date: shortDate(p.from) }), t('v.buyOn', { date: shortDate(p.to) })]] : []
  return (
    <motion.div style={{ display: 'grid', gap: 9 }} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.24, ease: EASE }}>
      <dl>{rows.map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}</dl>
      <p role="status">{a.series ? <>{a.enough && <b>{a.later_break ? t('r.enoughTo', { date: shortDate(a.later_break.date) }) : t('answers.enough')}. </b>}{verdict(a, t)}</> : way === 'chase' ? t('answers.chaseNone', { date: longDate(data.over.date) }) : t('answers.holdNone', { date: longDate(data.over.date) })}
        {way === 'cash' && !cash.give_back && ` ${t('answers.cashNoBack', { days: data.check_days })}`}
        {slip && ` ${slip.days === null ? t('answers.holdStuck', { order: slip.order_id }) : t(slip.days === 1 ? 'answers.holdSlipOne' : 'answers.holdSlip', { order: slip.order_id, days: slip.days })}`}</p>
      {move.isError && <ErrorNote text={errorText(move.error)} />}
      {way === 'chase' && bill && <button className="go" onClick={() => ui.openComposer({ partyId: bill.party_id, intent: 'reminder', invoiceId: bill.invoice_id, payBy: chase.by })}><ChatTextIcon size={20} /><span>{t('v.write')}</span></button>}
      {way === 'cash' && <button className="go" onClick={() => navigate('/app/book#fixes')}>{t('answers.askWay')}</button>}
      {way === 'hold' && p && <Hold disabled={move.isPending} onDone={() => move.mutate({ id: p.record_id, to: p.to }, { onSuccess: () => ui.toast(t('answers.moved', { number: p.number, date: longDate(p.to) })) })}>{t('b.hold', { date: shortDate(p.to) })}</Hold>}
      <p style={{ textAlign: 'center' }}>{t(way === 'chase' ? 'v.youSend' : 'v.youDecide')}</p>
    </motion.div>
  )
}

const Mark = ({ ok, i }: { ok: boolean; i: number }) => <svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><motion.circle cx="10" cy="10" r="9" initial={false} animate={{ fill: ok ? '#f7c65b' : 'rgba(0,0,0,0)', stroke: ok ? '#f7c65b' : '#ffffff' }} transition={{ duration: 0.2, delay: i * 0.012 }} strokeWidth="1.5" /><path d={ok ? 'M6 10.4 8.8 13 14 7.4' : 'M7 7l6 6M13 7l-6 6'} fill="none" stroke={ok ? '#241400' : '#fff'} strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" /></svg>

/** The goods on the rack, 13 pieces: the ones not lit are not paid for. Round bar for metal, plain stacked lots for anything else. */
function Bars({ lit, metal }: { lit: number; metal: boolean }) {
  const at: [number, number][] = []
  ;[5, 4, 4].forEach((k, r) => { for (let i = 0; i < k; i++) at.push([22 + i * 19 + (r ? 9.5 : 0), 74 - r * 17.5]) })
  return (
    <svg className="draw" viewBox="0 0 200 92" aria-hidden="true">{at.map(([x, y], i) => (
      <g key={i} className={i < lit ? 'on' : ''} style={{ transitionDelay: `${0.13 + i * 0.02}s` }}>
        {metal ? <><path d={`M${x + 5} ${y - 7}l82 -26M${x + 7} ${y + 5}l82 -26`} /><circle cx={x} cy={y} r="8.6" /><circle cx={x} cy={y} r="3" /></> : <><rect x={x - 8} y={y - 7} width="16" height="14" rx="2" /><circle cx={x} cy={y} r="2.4" /></>}
      </g>
    ))}</svg>
  )
}

const Truck = () => <svg width="126" height="62" viewBox="0 0 126 62" fill="none" stroke="currentColor" strokeWidth="1.4" strokeLinejoin="round" aria-hidden="true"><path d="M2 12h78v34H2zM80 20h20l14 13v13H80M100 20v13h14" /><path d="M2 46h9M27 46h54M97 46h22" /><circle cx="19" cy="49" r="8" /><circle cx="19" cy="49" r="3" /><circle cx="89" cy="49" r="8" /><circle cx="89" cy="49" r="3" /><path d="M114 38h5v5h-5" /></svg>
