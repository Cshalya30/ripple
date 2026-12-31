import { useEffect, useId, useRef, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { compact, dayDate, rupees, shortDate } from '../lib/format'
import type { SeriesPoint } from '../lib/types'

/** Amount used each day against the limit. One series, so no legend: the limit line is named where it ends. Red is only what is over. */
export function LimitChart({ days, ghost, label, height = 260 }: { days: SeriesPoint[]; /** the same days without the change, drawn thin and dashed */ ghost?: SeriesPoint[]; label: string; height?: number }) {
  const { t } = useTranslation()
  const box = useRef<HTMLDivElement>(null)
  const clip = useId()
  const [width, setWidth] = useState(640)
  const [at, setAt] = useState<number | null>(null)
  useEffect(() => {
    if (!box.current) return
    const observer = new ResizeObserver(([entry]) => setWidth(Math.max(260, entry.contentRect.width)))
    observer.observe(box.current)
    return () => observer.disconnect()
  }, [])
  if (!days.length) return null
  const pad = { l: 56, r: 12, t: 30, b: 28 }
  const w = width - pad.l - pad.r
  const h = height - pad.t - pad.b
  const limit = days[0].limit_paise!
  const used = days.map((d) => d.limit_paise! - d.room_paise!) // keeps falling below zero when the account is in credit
  const before = ghost?.map((d) => d.limit_paise! - d.room_paise!) ?? []
  const top = Math.max(limit, ...used, ...before)
  const low = Math.min(...used, ...before, limit)
  const span = Math.max(top - low, limit * 0.05)
  const min = Math.max(Math.min(0, low), low - span * 0.35)
  const max = top + span * 0.12
  const x = (i: number) => pad.l + ((i + 0.5) / days.length) * w
  const y = (v: number) => pad.t + (1 - (v - min) / (max - min)) * h
  // A balance holds until the next change, so the line steps instead of sloping.
  const line = (values: number[]) => values.map((v, i) => {
    const left = pad.l + (i / days.length) * w
    const right = pad.l + ((i + 1) / days.length) * w
    return `${i ? 'L' : 'M'}${left.toFixed(1)},${y(v).toFixed(1)}L${right.toFixed(1)},${y(v).toFixed(1)}`
  }).join('')
  const step = line(used)
  const area = `${step}L${pad.l + w},${y(min)}L${pad.l},${y(min)}Z`
  const every = Math.max(1, Math.ceil(days.length / Math.max(2, Math.floor(w / 76))))
  const ticks = [min, (min + limit) / 2, limit]
  const first = days.findIndex((d) => d.room_paise! < 0)
  const shown = at ?? null
  const move = (clientX: number, left: number) => {
    const i = Math.floor(((clientX - left - pad.l) / w) * days.length)
    setAt(i >= 0 && i < days.length ? i : null)
  }
  return (
    <div ref={box} className="limit-chart">
      <svg width={width} height={height} role="img" aria-label={label} tabIndex={0}
        onPointerMove={(e) => move(e.clientX, e.currentTarget.getBoundingClientRect().left)} onPointerDown={(e) => move(e.clientX, e.currentTarget.getBoundingClientRect().left)}
        onPointerLeave={() => setAt(null)} onBlur={() => setAt(null)}
        onKeyDown={(e) => {
          const by = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0
          if (by) { e.preventDefault(); setAt((i) => Math.min(days.length - 1, Math.max(0, (i ?? (first >= 0 ? first - by : -by)) + by))) }
        }}>
        <defs>
          <pattern id={`${clip}-dots`} width="5" height="5" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r=".95" fill="var(--fill-dot)" /></pattern>
          <pattern id={`${clip}-bad`} width="5" height="5" patternUnits="userSpaceOnUse"><rect width="5" height="5" fill="var(--bad-wash)" /><circle cx="1.5" cy="1.5" r="1.25" fill="var(--bad-dot)" /></pattern>
          <clipPath id={`${clip}-in`}><rect x={pad.l} y={y(limit)} width={w} height={Math.max(0, y(min) - y(limit))} /></clipPath>
          <clipPath id={`${clip}-over`}><rect x={pad.l} y={0} width={w} height={Math.max(0, y(limit))} /></clipPath>
        </defs>
        {ticks.map((v, i) => <text key={i} x={pad.l - 8} y={y(v) + 4} textAnchor="end" className="axis">{compact(v)}</text>)}
        {days.map((d, i) => i % every === 0 && <text key={d.day} x={x(i)} y={height - 8} textAnchor="middle" className="axis">{shortDate(d.date)}</text>)}
        <path d={area} fill={`url(#${clip}-dots)`} clipPath={`url(#${clip}-in)`} />
        <path d={area} fill={`url(#${clip}-bad)`} clipPath={`url(#${clip}-over)`} />
        {ghost && <path d={line(before)} className="ghost-line" />}
        <path d={step} className="used-line" clipPath={`url(#${clip}-in)`} />
        <path d={step} className="over-line" clipPath={`url(#${clip}-over)`} />
        <line x1={pad.l} x2={pad.l + w} y1={y(limit)} y2={y(limit)} className="limit-line" />
        <text x={pad.l} y={pad.t - 14} className="limit-name">{t('bank.limitLine', { limit: rupees(limit) })}</text>
        {shown !== null && <line x1={x(shown)} x2={x(shown)} y1={pad.t} y2={pad.t + h} className="cross" />}
        {shown !== null && <circle cx={x(shown)} cy={y(used[shown])} r={5} className={days[shown].room_paise! < 0 ? 'dot over' : 'dot'} />}
      </svg>
      {shown !== null && (
        <div className="chart-tip" style={{ left: Math.min(Math.max(0, x(shown) + 12), Math.max(0, width - 208)), top: 34 }} role="status">
          <b>{dayDate(days[shown].date)}</b>
          <span>{t('bank.usedCol')} {rupees(days[shown].used_paise)}</span>
          <strong className={days[shown].room_paise! < 0 ? 'bad' : ''}>
            {days[shown].room_paise! < 0 ? t('bank.over', { over: rupees(-days[shown].room_paise!) }) : t('bank.left', { room: rupees(days[shown].room_paise) })}
          </strong>
        </div>
      )}
    </div>
  )
}
