import { useState } from 'react'
import { useTranslation } from 'react-i18next'

export interface Column { index: number; heading: string; field: string | null; sample: string }
const FIELDS = { BILLS: ['date', 'ref', 'party', 'amount', 'due'], STOCK: ['name', 'quantity', 'value'] } as const
type Field = (typeof FIELDS)['BILLS' | 'STOCK'][number]
const ROW = 58

/** The columns in the owner's file on the left, what Ripple keeps on the right, a wire for each match. A column with no match is marigold and can be matched here. */
export function Mapping({ stock, columns, fix, onFix }: { stock: boolean; columns: Column[]; fix: Record<number, string>; onFix: (fix: Record<number, string>) => void }) {
  const { t } = useTranslation()
  const [open, setOpen] = useState<number | null>(null)
  const fields: readonly Field[] = stock ? FIELDS.STOCK : FIELDS.BILLS
  const taken = new Set(columns.map((c) => c.field))
  const tall = Math.max(columns.length, fields.length) * ROW
  const choose = (column: Column, field: string) => {
    const next = { ...fix, [column.index]: field }
    for (const c of columns) if (field && c.index !== column.index && c.field === field) next[c.index] = ''
    setOpen(null)
    onFix(next)
  }
  return (
    <div className="mapping" style={{ minHeight: tall }}>
      <div className="map-side">
        <h3>{t('p.yourCols')}</h3>
        <ul>{columns.map((c) => (
          <li key={c.index} className={c.field ? 'on' : fix[c.index] === '' ? 'left' : 'off'}>
            <span className="map-name"><b>{c.heading}</b><small>{c.sample}</small></span>
            {c.field && open !== c.index
              ? <button className="map-change" onClick={() => setOpen(c.index)}><span className="map-to">{t(`p.f_${c.field as Field}`)}</span><span className="sr-only">{t('p.matchIt', { column: c.heading })}</span></button>
              : <select className="select" aria-label={t('p.matchIt', { column: c.heading })} value={c.field ?? ''} onChange={(e) => choose(c, e.target.value)}>
                  <option value="">{t('p.leaveOut')}</option>
                  {fields.map((f) => <option key={f} value={f}>{t(`p.f_${f}`)}</option>)}
                </select>}
          </li>
        ))}</ul>
      </div>
      <svg className="map-wires" viewBox={`0 0 100 ${tall}`} preserveAspectRatio="none" style={{ height: tall }} aria-hidden="true">
        {columns.map((c, i) => {
          const to = fields.indexOf(c.field as Field)
          const y = i * ROW + ROW / 2
          return to < 0 ? <path key={c.index} className="off" d={`M0 ${y} H22`} /> : <path key={c.index} d={`M0 ${y} C 52 ${y} 48 ${to * ROW + ROW / 2} 100 ${to * ROW + ROW / 2}`} />
        })}
      </svg>
      <div className="map-side map-ours">
        <h3>{t('p.ourCols')}</h3>
        <ul>{fields.map((f) => <li key={f} className={taken.has(f) ? 'on' : 'off'}><b>{t(`p.f_${f}`)}</b>{!taken.has(f) && <small>{t('p.notInFile')}</small>}</li>)}</ul>
      </div>
    </div>
  )
}
