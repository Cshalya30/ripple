import { useTranslation } from 'react-i18next'
import { Link, useParams } from 'react-router-dom'
import { Statements } from '../components/Statements'
import { ErrorNote, SkeletonRows, Status } from '../components/ui'
import { errorText } from '../lib/api'
import { longDate, longMonth, rupees } from '../lib/format'
import { useClients } from '../lib/queries'
import type { ClientRow } from '../lib/types'
import { Meter } from './Bank'

/** A CA's desk: every business that has let them in, trouble first, and one client's statement. */
export default function Clients() {
  const { t } = useTranslation()
  const { id } = useParams()
  const list = useClients()
  if (list.isLoading) return <div className="page"><SkeletonRows rows={4} h={72} /></div>
  if (list.isError || !list.data) return <div className="page"><ErrorNote text={errorText(list.error)} retry={() => list.refetch()} /></div>
  const clients = list.data.clients
  if (id) {
    const c = clients.find((x) => x.id === id)
    return (
      <div className="page">
        <p><Link to="/app/clients">{t('ca.all')}</Link></p>
        {c ? <>
          <h1 className="page-title">{c.name}</h1>
          {c.is_sample && <p className="muted">{t('ca.sample')}</p>}
          {c.account && <Meter account={c.account} />}
          <Warnings c={c} />
          <Statements client={c.id} />
        </> : <p>{t('ca.gone')}</p>}
      </div>
    )
  }
  return (
    <div className="page">
      <h1 className="page-title">{t('ca.title')}</h1>
      {clients.length === 0 ? <p className="lead">{t('ca.none')}</p> : (
        <ul className="clients">{clients.map((c) => (
          <li key={c.id}>
            <Link to={`/app/clients/${encodeURIComponent(c.id)}`}>
              <span className="client-name">{c.name}{c.is_sample && <small> {t('ca.sampleShort')}</small>}</span>
              <span className="client-power">{c.account?.drawing_power_paise != null ? <>{t('st.powerName')} <b>{rupees(c.account.drawing_power_paise)}</b></> : t('ca.noPower')}</span>
              <span className="client-used">{c.account && <>{t('ca.used')} <b>{rupees(c.account.used_paise)}</b></>}</span>
              <span className="client-state"><Warnings c={c} fine /></span>
            </Link>
          </li>
        ))}</ul>
      )}
    </div>
  )
}

function Warnings({ c, fine }: { c: ClientRow; fine?: boolean }) {
  const { t } = useTranslation()
  if (!c.account) return <Status tone="attn">{t('ca.noAccount')}</Status>
  if (!c.account.warnings.length) return fine ? <Status tone="in">{c.latest ? t('ca.fine', { month: longMonth(c.latest.period) }) : t('ca.ok')}</Status> : null
  return <>{c.account.warnings.map((w) => <Status key={w} tone={w.startsWith('USED') || w === 'STATEMENT_TOO_OLD' ? 'out' : 'attn'}>{t(`bank.warn_${w}`, { date: longDate(c.account!.statement.too_old_from) })}</Status>)}</>
}
