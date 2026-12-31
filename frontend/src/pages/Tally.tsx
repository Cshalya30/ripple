import { useRef, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Link, useNavigate } from 'react-router-dom'
import { Mapping, type Column } from '../components/Mapping'
import { Place } from '../components/Place'
import { ErrorNote, Status } from '../components/ui'
import { api, errorText } from '../lib/api'
import { longDate, rupees, shortDate } from '../lib/format'
import { useMe, useWrite } from '../lib/queries'
import { useUI } from '../lib/store'
import { parseWhole } from '../lib/validate'

type Report = 'RECEIVABLE' | 'PAYABLE' | 'STOCK'
interface LeftOut { line: number; text: string; reason: string }
interface Row {
  line: number; status: 'new' | 'changed' | 'same' | 'paid_here' | 'other_unit'
  party?: string; number?: string; due_date?: string; amount_paise?: number; no_due_date?: boolean
  name?: string; quantity?: string; unit?: string; value_paise?: number | null
}
interface Preview {
  draft_id: string; filename: string; report: Report; format: string; company: string | null; period: string | null; as_of: string | null
  columns: Column[]; lines: number; understood: number; total_paise: number; file_total_paise: number | null; left_out: LeftOut[]; rows: Row[]; same: number
  missing: { id: string; party?: string; number?: string; amount_paise?: number; name?: string; was?: string; our_unit?: string }[]
  overdue: { count: number; amount_paise: number }
}

const REPORTS: { key: Report; sample: string }[] = [
  { key: 'RECEIVABLE', sample: 'bills-receivable.xlsx' }, { key: 'PAYABLE', sample: 'bills-payable.xlsx' }, { key: 'STOCK', sample: 'stock-summary.xlsx' },
]
const FEW = 8

/** A Tally export goes in. Nothing is saved until the person has seen what was read and what was not. */
export default function Tally() {
  const { t } = useTranslation()
  const me = useMe().data
  const ui = useUI()
  const navigate = useNavigate()
  const [files, setFiles] = useState<Partial<Record<Report, Preview>>>({})
  const [errors, setErrors] = useState<Partial<Record<Report, unknown>>>({})
  const [busy, setBusy] = useState<Report | 'samples' | null>(null)
  const [close, setClose] = useState(true)
  const [days, setDays] = useState('60')
  const save = useWrite((body: unknown) => api.post('/tally/apply', body))

  const [fixes, setFixes] = useState<Partial<Record<Report, Record<number, string>>>>({})
  const given = useRef<Partial<Record<Report, File>>>({})

  const read = async (report: Report, file: File, fix: Record<number, string> = {}) => {
    given.current[report] = file
    setFixes((f) => ({ ...f, [report]: fix }))
    setErrors((e) => ({ ...e, [report]: undefined }))
    try {
      const seen = await api.upload<Preview>(`/tally/preview?report=${report}${Object.keys(fix).length ? `&fix=${Object.entries(fix).map(([k, v]) => `${k}:${v}`).join(',')}` : ''}`, file)
      setFiles((f) => ({ ...f, [report]: seen }))
    } catch (error) {
      setFiles((f) => ({ ...f, [report]: undefined }))
      setErrors((e) => ({ ...e, [report]: error }))
    }
  }
  const pick = async (report: Report, file: File) => { setBusy(report); await read(report, file); setBusy(null) }
  const useSamples = async () => {
    setBusy('samples')
    for (const r of REPORTS) {
      try {
        const got = await fetch(`/api/tally/samples/${r.sample}`, { credentials: 'same-origin' })
        await read(r.key, new File([await got.blob()], r.sample))
      } catch (error) { setErrors((e) => ({ ...e, [r.key]: error })) }
    }
    setBusy(null)
  }

  const chosen = REPORTS.map((r) => files[r.key]).filter((f): f is Preview => !!f)
  const missing = chosen.reduce((n, f) => n + f.missing.length, 0)
  const leftOut = chosen.reduce((n, f) => n + f.left_out.length + f.rows.filter((r) => r.status === 'paid_here' || r.status === 'other_unit').length, 0)
  const overdue = files.RECEIVABLE?.overdue
  const wait = parseWhole(days, 0, 365, t('tally.overdueDays'))
  const nothing = !chosen.length || !chosen.some((f) => f.understood)

  const columns = chosen.flatMap((f) => f.columns)
  const matched = columns.filter((c) => c.field).length

  const submit = () => save.mutate({ draft_ids: chosen.map((f) => f.draft_id), close_missing: close, overdue_days: wait.ok ? wait.value : 60 }, {
    onSuccess: () => { ui.toast(t('tally.saved')); navigate('/app/today') },
  })

  return (
    <Place className="tally" bare title={t('p.bring')} sub={t('p.bringWhy')}
      actions={me?.business.is_sample ? <button className="btn btn-primary" disabled={busy !== null} onClick={() => void useSamples()}>{busy === 'samples' ? t('tally.reading') : t('tally.useSamples')}</button> : undefined}
      facts={chosen.length ? [
        { k: t('p.read'), n: chosen.reduce((n, f) => n + f.understood, 0) },
        { k: t('p.matched'), n: `${matched}/${columns.length}`, tone: 'good' },
        { k: t('p.look'), n: leftOut + columns.length - matched, tone: leftOut + columns.length - matched ? 'warn' : undefined },
      ] : []}>
      <section className="leaf" aria-labelledby="from-title">
        <h2 className="section-title" id="from-title">{t('p.from')}</h2>
        <ul className="sources">
          <li className="on"><a href="#tally-files" onClick={(e) => { e.preventDefault(); document.getElementById('tally-files')?.scrollIntoView({ behavior: 'smooth' }) }}><b>{t('p.fromTally')}</b><span>{t('p.fromTallyWhy')}</span></a></li>
          <li><Link to="/setup#sheet"><b>{t('p.fromExcel')}</b><span>{t('p.fromExcelWhy')}</span></Link></li>
          <li><Link to="/setup"><b>{t('p.fromWords')}</b><span>{t('p.fromWordsWhy')}</span></Link></li>
          <li className="soon"><b>{t('p.fromPdf')}</b><em>{t('p.built')}</em></li>
        </ul>
      </section>
      <div className="leaf" id="tally-files">
      <h2 className="section-title">{t('p.fromTally')}</h2>
      <div className="tally-grid">{REPORTS.map((r) => (
        <section key={r.key} className="tally-file">
          <div className="tally-head">
            <div>
              <h2>{t(`tally.${r.key}`)}</h2>
              <p className="muted">{t(`tally.${r.key}_why`)}</p>
            </div>
            <label className={`btn ${files[r.key] ? 'btn-quiet' : 'btn-secondary'}`} aria-disabled={busy !== null}>
              {busy === r.key ? t('tally.reading') : files[r.key] ? t('tally.another') : t('tally.choose')}
              <input type="file" className="sr-only" accept=".xlsx,.xml,.xls,.html,.htm" disabled={busy !== null} aria-label={`${t('tally.choose')}: ${t(`tally.${r.key}`)}`}
                onChange={(e) => { const file = e.target.files?.[0]; if (file) void pick(r.key, file); e.currentTarget.value = '' }} />
            </label>
          </div>
          {errors[r.key] != null && <ErrorNote text={errorText(errors[r.key])} />}
          {files[r.key] && <Read file={files[r.key]!} fix={fixes[r.key] ?? {}} onFix={(fix) => void read(r.key, given.current[r.key]!, fix)} />}
        </section>
      ))}</div>
      {!chosen.length && <Joins />}
      <p className="small muted">{t('tally.samples')} {REPORTS.map((r, i) => (
        <span key={r.key}>{i > 0 && ', '}<a href={`/api/tally/samples/${r.sample}`} download>{t(`tally.${r.key}`)}</a> (<a href={`/api/tally/samples/${r.sample.replace('.xlsx', '.xml')}`} download>XML</a>)</span>
      ))}</p>

      {chosen.length > 0 && (
        <section className="tally-save">
          {overdue && overdue.count > 0 && (
            <label className="field">
              <span className="field-label">{t('tally.overdue', { count: overdue.count, amount: rupees(overdue.amount_paise) })}</span>
              <span className="row"><input className="input" style={{ width: 90 }} inputMode="numeric" value={days} aria-invalid={!wait.ok} onChange={(e) => setDays(e.target.value)} /> {t('tally.overdueDays')}</span>
              {!wait.ok && <span className="small bad-text">{wait.error}</span>}
            </label>
          )}
          {missing > 0 && <label className="check"><input type="checkbox" checked={close} onChange={(e) => setClose(e.target.checked)} /> {t('tally.close', { count: missing })}</label>}
          {leftOut > 0 && <p><Status tone="attn">{t('tally.willLeave', { count: leftOut })}</Status></p>}
          {save.isError && <ErrorNote text={errorText(save.error)} />}
          <div className="row-wrap">
            <button className="btn btn-primary" disabled={nothing || save.isPending || busy !== null || !wait.ok} onClick={submit}>{save.isPending ? t('tally.saving') : t('tally.save')}</button>
            <span className="muted">{t('tally.nothingYet')}</span>
          </div>
        </section>
      )}
      <p className="small muted">{t('tally.notReal')} <Link to="/app/bank">{t('tally.bankToo')}</Link></p>
      </div>
    </Place>
  )
}

const KEEPS = ['owesRec', 'oweRec', 'stockRec', 'limitRec'] as const
/** What the three files become: one wire from each file to what Ripple keeps. The bank limit is typed in, so its wire is broken until it is. */
function Joins() {
  const { t } = useTranslation()
  return (
    <div className="joins">
      <svg viewBox="0 0 1200 90" preserveAspectRatio="none" aria-hidden="true">{[0, 1, 2].flatMap((f) => [-12, -6, 0, 6, 12].map((o) => <path key={`${f}${o}`} d={`M${200 + f * 400 + o} 0C${200 + f * 400 + o} 45 ${150 + f * 300 + o} 45 ${150 + f * 300 + o} 90`} vectorEffect="non-scaling-stroke" />))}</svg>
      <ul>{KEEPS.map((k) => <li key={k}>{k === 'limitRec' ? <Link to="/app/bank">{t('v.limitRec')}</Link> : t(`v.${k}`)}</li>)}</ul>
    </div>
  )
}

function Read({ file: f, fix, onFix }: { file: Preview; fix: Record<number, string>; onFix: (fix: Record<number, string>) => void }) {
  const { t } = useTranslation()
  const [all, setAll] = useState(false)
  const stock = f.report === 'STOCK'
  const rows = all ? f.rows : f.rows.slice(0, FEW)
  const agrees = f.file_total_paise === null ? null : f.file_total_paise === f.total_paise
  return (
    <div className="tally-read">
      <p className="lead">{t(stock ? 'tally.readItems' : 'tally.readBills', { count: f.understood, amount: rupees(f.total_paise) })}</p>
      <p className="muted">{[f.company, f.as_of ? t('tally.asOf', { date: longDate(f.as_of) }) : null, f.filename].filter(Boolean).join(', ')}</p>
      {agrees === true && <p><Status tone="in">{t('tally.totalSame')}</Status></p>}
      {agrees === false && <p><Status tone="attn">{t('tally.totalOther', { file: rupees(f.file_total_paise), read: rupees(f.total_paise) })}</Status></p>}

      {f.columns.length > 0 && <Mapping stock={stock} columns={f.columns} fix={fix} onFix={onFix} />}

      {f.left_out.length > 0 && (
        <div className="left-out">
          <h3>{t('tally.leftOut', { count: f.left_out.length })}</h3>
          <ul>{f.left_out.map((x, i) => (
            <li key={i}><strong>{t(`tally.why_${x.reason}`)}</strong><span>{x.line > 0 && t('tally.line', { n: x.line })} {x.text}</span></li>
          ))}</ul>
        </div>
      )}
      {f.rows.length > 0 && (
        <div className="table-wrap">
          <table className="table">
            <thead><tr>{stock ? <><th>{t('tally.item')}</th><th className="money">{t('tally.quantity')}</th><th className="money">{t('tally.value')}</th></>
              : <><th>{t('tally.party')}</th><th>{t('tally.bill')}</th><th>{t('tally.due')}</th><th className="money">{t('tally.amount')}</th></>}<th>{t('tally.change')}</th></tr></thead>
            <tbody>{rows.map((r) => (
              <tr key={r.line}>
                {stock ? <><td>{r.name}</td><td className="money">{r.quantity} {r.unit}</td><td className="money">{rupees(r.value_paise)}</td></>
                  : <><td>{r.party}</td><td>{r.number}</td><td>{shortDate(r.due_date)}{r.no_due_date && <small className="muted"> {t('tally.noDue')}</small>}</td><td className="money">{rupees(r.amount_paise)}</td></>}
                <td className={r.status === 'paid_here' || r.status === 'other_unit' ? 'bad-text' : 'muted'}>{t(`tally.is_${r.status}`)}</td>
              </tr>
            ))}</tbody>
          </table>
        </div>
      )}
      {f.rows.length > FEW && <button className="btn btn-quiet" onClick={() => setAll(!all)}>{all ? t('tally.fewer') : t('tally.showAll', { count: f.rows.length })}</button>}
      {f.missing.length > 0 && (
        <details>
          <summary>{t(stock ? 'tally.missingItems' : 'tally.missingBills', { count: f.missing.length })}</summary>
          <ul>{f.missing.map((m) => <li key={m.id}>{stock ? `${m.name}, ${m.was} ${m.our_unit}` : `${m.party}, ${m.number}, ${rupees(m.amount_paise)}`}</li>)}</ul>
        </details>
      )}
    </div>
  )
}
