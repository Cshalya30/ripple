import { AnimatePresence, animate, motion } from 'motion/react'
import { useEffect, useLayoutEffect, useRef, useState, type KeyboardEvent, type PointerEvent } from 'react'
import { useTranslation } from 'react-i18next'
import { compact, dayDate, daysBetween, longDate, rupees, shortDate, weekday } from '../lib/format'
import { EASE, useCalm } from './kit'
import { Seg } from './ui'

export interface DayRoom { date: string; room: number }
/** The late bill that travels over the days: when it was due, and when its money comes in this run. */
export interface Coming { who: string; amount: number; due: string; day: string; late: boolean; onPick?: () => void }
interface View { v: number[]; n: number; top: number; bot: number }

/** A round number at or under `n`, for the lines behind the chart. */
function round(n: number): number {
  const p = 10 ** Math.floor(Math.log10(Math.max(1, n)))
  return ([5, 2.5, 2, 1].find((k) => k * p <= n) ?? 1) * p
}

/** The numbers on screen, moving from wherever they are now, so a new choice can interrupt the last one. */
function useView(room: number[], n: number, top: number, bot: number): View {
  const calm = useCalm()
  const now = useRef<View>({ v: room, n, top, bot })
  const [seen, setSeen] = useState(now.current)
  const key = room.join()
  useEffect(() => {
    const from = now.current
    const run = animate(0, 1, { duration: calm ? 0 : 0.5, ease: EASE, onUpdate: (k) => {
      const mix = (a: number | undefined, b: number) => (a === undefined ? b : a + (b - a) * k)
      now.current = { v: room.map((y, i) => mix(from.v[i], y)), n: mix(from.n, n), top: mix(from.top, top), bot: mix(from.bot, bot) }
      setSeen(now.current)
    } })
    return () => run.stop()
  }, [key, n, top, bot]) // eslint-disable-line react-hooks/exhaustive-deps
  return seen
}

/** What is left on each day, as one stepped line over the limit. Orange only where it is crossed. `base` is the same days if nothing is done. */
export function Live({ days, base, limit, title, ranges, range, setRange, at, setAt, coming }: {
  days: DayRoom[]; base?: DayRoom[]; limit: boolean; title: string; ranges: number[]; range: number; setRange: (n: number) => void
  at: number | null; setAt: (i: number | null) => void; coming?: Coming
}) {
  const { t } = useTranslation()
  const box = useRef<HTMLDivElement>(null)
  const [W, setW] = useState(0)
  useLayoutEffect(() => { const o = new ResizeObserver(([e]) => setW(e.contentRect.width)); o.observe(box.current!); return () => o.disconnect() }, [])
  const n = Math.min(range, days.length)
  const seen = [...days.slice(0, n), ...(base ?? []).slice(0, n)].map((d) => d.room)
  const hi = Math.max(...seen, 100), lo = Math.min(...seen, 0)
  const top = hi * 1.12, bot = Math.min(lo * 1.35, -hi * 0.1)
  const s = useView(days.map((d) => d.room), n, top, bot), g = useView((base ?? days).map((d) => d.room), n, top, bot)

  const phone = W < 400, R = W < 560 ? 52 : 66, T = coming ? 58 : 16, H = phone ? 210 : coming ? 292 : 334, w = Math.max(1, W - R), cw = w / s.n
  const X = (i: number) => i * cw, Y = (v: number) => T + ((s.top - v) / (s.top - s.bot)) * H, zero = Y(0)
  const N = Math.min(days.length, Math.ceil(s.n))
  const line = (v: number[]) => {
    let p = `M0 ${Y(v[0])}`
    for (let i = 1; i < Math.min(N, v.length); i++) {
      const a = Y(v[i - 1]), b = Y(v[i]), r = Math.min(7, cw / 3, Math.abs(b - a) / 2), k = Math.sign(b - a)
      p += r < 0.6 ? `H${X(i)}V${b}` : `H${X(i) - r}Q${X(i)} ${a} ${X(i)} ${a + k * r}V${b - k * r}Q${X(i)} ${b} ${X(i) + r} ${b}`
    }
    return p + `H${w}`
  }
  const runs: [number, number][] = [] // the stretches over the limit
  for (let i = 0; i < N; i++) if (s.v[i] < -1) { const last = runs[runs.length - 1]; if (last && last[1] === i) last[1] = i + 1; else runs.push([i, i + 1]) }
  const step = round(hi / 2), grid = Array.from({ length: Math.floor(hi / step) }, (_, i) => (i + 1) * step)
  const small = n <= 21, every = small ? (phone ? 4 : 1) : n <= 45 ? (phone ? 14 : 7) : phone ? 30 : 14
  const low = days.slice(0, n).reduce((m, d, i, all) => (d.room < all[m].room ? i : m), 0)
  const say = (room: number) => (room < 0 ? t(limit ? 'v.over' : 'v.shortBy', { over: rupees(-room) }) : t('v.roomLeft', { room: rupees(room) }))
  const pick = (e: PointerEvent) => { const i = Math.floor((e.clientX - box.current!.getBoundingClientRect().left) / cw); setAt(i >= 0 && i < n ? i : null) }
  const key = (e: KeyboardEvent) => {
    const k = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0
    if (k) { e.preventDefault(); setAt(Math.max(0, Math.min(n - 1, (at ?? low) + k))) } else if (e.key === 'Escape') setAt(null)
  }
  const on = at !== null && at < n ? at : null
  const start = days[0]?.date
  const place = (iso: string) => Math.max(0, Math.min(n - 1, daysBetween(start, iso)))
  const keyAt = coming && place(coming.day), dueAt = coming && place(coming.due)
  const edge = (i: number) => Math.max(phone ? 56 : 74, Math.min(w - (phone ? 56 : 74), X(i + 0.5))) // the label stays inside the chart
  return (
    <div className="live">
      <header><h2>{title}</h2>{ranges.length > 1 && <Seg label={title} value={String(range)} onChange={(v) => { setAt(null); setRange(Number(v)) }} options={ranges.map((r) => ({ value: String(r), label: t('common.days', { count: r }) }))} />}</header>
      <div className="plot" ref={box} style={{ height: T + H + 44 }} tabIndex={0} role="img" aria-label={`${title}. ${t('r.nextN', { n })}. ${say(days[low].room)}, ${longDate(days[low].date)}.`}
        onKeyDown={key} onBlur={() => setAt(null)} onPointerMove={pick} onPointerDown={pick} onPointerLeave={() => setAt(null)}>
        {W > 0 && <>
          <svg width={W} height={T + H + 44} aria-hidden="true">
            <defs>
              <pattern id="live-a" width="5" height="5" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r=".95" fill="var(--fill-dot)" /></pattern>
              <pattern id="live-r" width="5" height="5" patternUnits="userSpaceOnUse"><rect width="5" height="5" fill="var(--bad-wash)" /><circle cx="1.5" cy="1.5" r="1.25" fill="var(--bad-dot)" /></pattern>
              <clipPath id="live-up"><rect width={w} height={Math.max(0, zero)} /></clipPath><clipPath id="live-in"><rect width={w} height={T + H + 40} /></clipPath>
            </defs>
            {grid.map((v) => <g key={v} className="gl"><path d={`M0 ${Y(v)}H${w}`} /><text x={W} y={Y(v) + 5} textAnchor="end">{compact(v)}</text></g>)}
            <g clipPath="url(#live-in)">
              {on !== null && <rect x={X(on)} width={cw} y={T - 6} height={H + 6} className="col" />}
              <path d={`${line(s.v)}V${zero}H0Z`} fill="url(#live-a)" clipPath="url(#live-up)" />
              {base && <path d={line(g.v)} className="was" />}
              {runs.map(([a, b]) => <rect key={a} x={X(a)} y={zero} width={cw * (b - a)} height={Math.max(0, Y(Math.min(...s.v.slice(a, b))) - zero)} rx={Math.min(5, cw / 3)} fill="url(#live-r)" stroke="var(--bad-dot)" />)}
              <path d={line(s.v)} className="ln" clipPath="url(#live-up)" />
            </g>
            <path d={`M0 ${zero}H${w}`} className="lim" /><text x={W} y={zero + 5} textAnchor="end" className="b">{limit ? t('v.limit') : '₹0'}</text>
            {days.slice(0, n).map((d, i) => i % every === 0 && X(i) < w - (small && !phone ? 0 : 40) && (
              <text key={d.date} x={small && !phone ? X(i + 0.5) : X(i)} y={T + H + (small && !phone ? 20 : 26)} textAnchor={small && !phone ? 'middle' : 'start'} className={i === (on ?? (small ? low : -1)) ? 'b' : ''}>
                {small && !phone ? <>{cw > 30 && <tspan>{weekday(d.date)}</tspan>}<tspan x={X(i + 0.5)} dy="19">{Number(d.date.slice(8))}</tspan></> : shortDate(d.date)}
              </text>
            ))}
            {on !== null && s.v[on] !== undefined && <g className="dot"><path d={`M${X(on + 0.5)} ${T - 6}V${T + H}`} /><circle cx={X(on + 0.5)} cy={Y(s.v[on])} r="6" /></g>}
          </svg>
          {coming && <div className="lane" style={{ width: w }}>
            <i /><b className="gap" style={{ left: X(Math.min(dueAt!, keyAt!) + 0.5), width: Math.abs(X(keyAt!) - X(dueAt!)) }} /><u className="ring" style={{ transform: `translateX(${X(dueAt! + 0.5)}px)` }} />
            <motion.div className="key" initial={false} animate={{ x: edge(keyAt!) }} transition={{ type: 'spring', stiffness: 420, damping: 34 }}><span className={coming.late ? 'late' : ''}>{coming.who.length > 14 ? `${coming.who.slice(0, 13)}…` : coming.who}{!phone && `, ${shortDate(coming.day)}`}</span></motion.div>
          </div>}
          <AnimatePresence>{on !== null && (
            <motion.div className="tip" initial={{ opacity: 0, scale: 0.97 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.12 }} style={{ left: Math.max(0, Math.min(W - 216, X(on + 0.5) - (X(on + 0.5) > W / 2 ? 228 : -12))), top: T + 8 }}>
              <b>{dayDate(days[on].date)}</b><p><em>{say(days[on].room)}</em></p>
              {coming && on === daysBetween(start, coming.day) && <p><span>{coming.who}</span><em>{rupees(coming.amount)}</em></p>}
            </motion.div>
          )}</AnimatePresence>
        </>}
      </div>
    </div>
  )
}
