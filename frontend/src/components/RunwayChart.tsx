import { useEffect, useMemo, useRef, useState } from 'react'
import { compact, dayDate, rupees, shortDate } from '../lib/format'
import type { Risk, SeriesPoint } from '../lib/types'

function useWidth<T extends HTMLElement>() {
  const ref = useRef<T>(null)
  const [width, setWidth] = useState(640)
  useEffect(() => {
    if (!ref.current) return
    const observer = new ResizeObserver(([entry]) => setWidth(Math.max(280, entry.contentRect.width)))
    observer.observe(ref.current)
    return () => observer.disconnect()
  }, [])
  return { ref, width }
}

/** Net position with the risk fan behind it. */
export function RunwayChart({ series, fan, buffer, window, height = 330, compare }: {
  series: SeriesPoint[]
  fan?: Risk['fan']
  buffer: number
  window: number
  height?: number
  compare?: SeriesPoint[]
}) {
  const { ref, width } = useWidth<HTMLDivElement>()
  const [hover, setHover] = useState<number | null>(null)
  const points = series.slice(0, window)
  const band = fan?.slice(0, window)
  const pad = { l: 66, r: 8, t: 18, b: 32 }
  const w = width - pad.l - pad.r
  const h = height - pad.t - pad.b

  const { min, max } = useMemo(() => {
    const values = [...points.map((p) => p.net_paise), buffer, 0, ...(band?.flatMap((b) => [b.p10_paise, b.p90_paise]) ?? []), ...(compare?.slice(0, window).map((p) => p.net_paise) ?? [])]
    const lo = Math.min(...values)
    const hi = Math.max(...values)
    const span = hi - lo || 1
    return { min: lo - span * 0.08, max: hi + span * 0.08 }
  }, [points, band, buffer, compare, window])

  if (!points.length) return null
  const x = (day: number) => pad.l + (day / Math.max(1, points.length - 1)) * w
  const y = (v: number) => pad.t + (1 - (v - min) / (max - min)) * h
  const line = (data: { day: number; v: number }[]) => data.map((p, i) => `${i ? 'L' : 'M'}${x(p.day).toFixed(1)},${y(p.v).toFixed(1)}`).join('')
  const netPath = line(points.map((p) => ({ day: p.day, v: p.net_paise })))
  const comparePath = compare ? line(compare.slice(0, window).map((p) => ({ day: p.day, v: p.net_paise }))) : null
  const bandPath = band?.length
    ? band.map((b, i) => `${i ? 'L' : 'M'}${x(b.day).toFixed(1)},${y(b.p90_paise).toFixed(1)}`).join('') +
      [...band].reverse().map((b) => `L${x(b.day).toFixed(1)},${y(b.p10_paise).toFixed(1)}`).join('') + 'Z'
    : null
  const p50Path = band?.length ? line(band.map((b) => ({ day: b.day, v: b.p50_paise }))) : null
  const lowest = points.reduce((a, b) => (b.net_paise < a.net_paise ? b : a), points[0])
  const rough = (max - min) / 4
  const unit = 10 ** Math.floor(Math.log10(rough))
  const step = [1, 2, 5, 10].map((k) => k * unit).find((k) => k >= rough) ?? unit * 10
  const yTicks = Array.from({ length: 12 }, (_, i) => (Math.ceil(min / step) + i) * step).filter((v) => v <= max)
  const xTicks = [0, Math.round((points.length - 1) / 3), Math.round(((points.length - 1) * 2) / 3), points.length - 1]
  const hovered = hover !== null ? points[hover] : null

  return (
    <div ref={ref} style={{ position: 'relative' }}>
      <svg width={width} height={height} role="img" aria-label={`Cash after dues over ${window} days. Lowest ${rupees(lowest.net_paise)} on ${dayDate(lowest.date)}.`}
        onMouseMove={(e) => {
          const rect = (e.currentTarget as SVGSVGElement).getBoundingClientRect()
          const day = Math.round(((e.clientX - rect.left - pad.l) / w) * (points.length - 1))
          setHover(day >= 0 && day < points.length ? day : null)
        }}
        onMouseLeave={() => setHover(null)}>
        <defs>
          <pattern id="cash-fill" width="5" height="5" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r=".95" fill="var(--fill-dot)" /></pattern>
          <pattern id="cash-bad" width="5" height="5" patternUnits="userSpaceOnUse"><rect width="5" height="5" fill="var(--bad-wash)" /><circle cx="1.5" cy="1.5" r="1.25" fill="var(--bad-dot)" /></pattern>
          <clipPath id="above-zero"><rect x={pad.l} y={0} width={w} height={Math.max(0, y(0))} /></clipPath>
          <clipPath id="below-zero"><rect x={pad.l} y={y(0)} width={w} height={Math.max(0, pad.t + h - y(0))} /></clipPath>
        </defs>
        
        {yTicks.map((v, i) => (
          v !== 0 && <line key={`l${i}`} x1={pad.l} x2={pad.l + w} y1={y(v)} y2={y(v)} stroke="var(--rule)" />
        ))}
        {yTicks.map((v, i) => (
          <text key={i} x={pad.l - 12} y={y(v) + 5} textAnchor="end" fontSize="14" fill="var(--text-2)">{compact(v)}</text>
        ))}
        {xTicks.map((d) => (
          <text key={d} x={x(d)} y={height - 8} textAnchor={d === 0 ? 'start' : d === points.length - 1 ? 'end' : 'middle'} fontSize="14" fill="var(--text-2)">
            {shortDate(points[d].date)}
          </text>
        ))}
        {bandPath && <path d={bandPath} fill="var(--text)" opacity={0.1} />}
        {p50Path && <path d={p50Path} fill="none" stroke="var(--text-2)" strokeWidth={1} strokeDasharray="3 3" />}
        <line x1={pad.l} x2={pad.l + w} y1={y(0)} y2={y(0)} stroke="var(--limit)" strokeWidth={1.5} />
        {buffer > 0 && <line x1={pad.l} x2={pad.l + w} y1={y(buffer)} y2={y(buffer)} stroke="var(--haldi)" strokeWidth={1} strokeDasharray="4 4" />}
        {buffer > 0 && <text x={pad.l + w} y={y(buffer) - 4} textAnchor="end" fontSize="14" fill="var(--haldi)">buffer {compact(buffer)}</text>}
        {comparePath && <path d={comparePath} fill="none" stroke="var(--text-3)" strokeWidth={1.5} strokeDasharray="2 3" />}
        <path d={`${netPath}L${x(points.length - 1)},${y(0)}L${x(0)},${y(0)}Z`} fill="url(#cash-fill)" clipPath="url(#above-zero)" />
        <path d={`${netPath}L${x(points.length - 1)},${y(0)}L${x(0)},${y(0)}Z`} fill="url(#cash-bad)" clipPath="url(#below-zero)" />
        <path d={netPath} fill="none" stroke="var(--line)" strokeWidth={1.8} strokeLinejoin="round" />
        <path d={netPath} fill="none" stroke="var(--out)" strokeWidth={2.2} clipPath="url(#below-zero)" />
        {lowest.net_paise < buffer && (
          <g>
            <circle cx={x(lowest.day)} cy={y(lowest.net_paise)} r={6} fill="var(--out)" />
            <text x={Math.min(x(lowest.day) + 14, pad.l + w - 190)} y={Math.min(y(lowest.net_paise) + 6, pad.t + h - 4)} fontSize="15" fontWeight="500" fill="var(--out)">
              {shortDate(lowest.date)} · {rupees(lowest.net_paise)}
            </text>
          </g>
        )}
        {hovered && <line x1={x(hovered.day)} x2={x(hovered.day)} y1={pad.t} y2={pad.t + h} stroke="var(--rule-strong)" />}
        {bandPath && <text x={pad.l + 4} y={pad.t + 10} fontSize="14" fill="var(--text-3)">{width < 420 ? 'Shaded: 8 in 10 likely outcomes' : 'Shaded: where 8 in 10 likely outcomes fall'}</text>}
      </svg>
      {hovered && (
        <div className="chart-tip" style={{ position: 'absolute', left: Math.min(x(hovered.day) + 10, width - 230), top: 8, minWidth: 230, pointerEvents: 'none' }}>
          <div className="tip-day">{dayDate(hovered.date)}</div>
          <div className="row"><span className="grow faint">Cash balance</span><span className="amt">{rupees(hovered.cash_paise)}</span></div>
          <div className="row"><span className="grow faint">Unpaid dues</span><span className="amt amt-out">{rupees(-hovered.unpaid_dues_paise)}</span></div>
          <div className="row"><span className="grow faint">Cash after dues</span><span className={`amt ${hovered.net_paise < 0 ? 'amt-out' : ''}`}>{rupees(hovered.net_paise)}</span></div>
          {band?.[hovered.day] && <div className="row"><span className="grow faint">Likely range</span><span className="amt">{compact(band[hovered.day].p10_paise)} to {compact(band[hovered.day].p90_paise)}</span></div>}
        </div>
      )}
    </div>
  )
}

export function RunwayTable({ series, fan, window }: { series: SeriesPoint[]; fan?: Risk['fan']; window: number }) {
  return (
    <div className="table-wrap" style={{ maxHeight: 320, overflowY: 'auto' }}>
      <table className="table dense">
        <thead><tr><th>Date</th><th className="money">Cash</th><th className="money">Unpaid dues</th><th className="money">Cash after dues</th>{fan && <th className="money">Low end</th>}{fan && <th className="money">High end</th>}</tr></thead>
        <tbody>
          {series.slice(0, window).map((p) => (
            <tr key={p.day}>
              <td className="mono">{shortDate(p.date)}</td>
              <td className="money">{rupees(p.cash_paise)}</td>
              <td className="money">{p.unpaid_dues_paise ? rupees(-p.unpaid_dues_paise) : '·'}</td>
              <td className={`money ${p.net_paise < 0 ? 'amt-out' : ''}`}>{rupees(p.net_paise)}</td>
              {fan && <td className="money">{fan[p.day] ? rupees(fan[p.day].p10_paise) : '·'}</td>}
              {fan && <td className="money">{fan[p.day] ? rupees(fan[p.day].p90_paise) : '·'}</td>}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
