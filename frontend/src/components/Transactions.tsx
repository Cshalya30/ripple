import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { api, errorText } from '../lib/api'
import { rupees, shortDate } from '../lib/format'
import { useTransactions, useWrite } from '../lib/queries'
import { useUI } from '../lib/store'
import { ErrorNote, SkeletonRows, Status } from './ui'

/** Every entry in the bank and cash book. */
export function Transactions() {
  const { t } = useTranslation()
  const [direction, setDirection] = useState('')
  const [medium, setMedium] = useState('')
  const ui = useUI()
  const tx = useTransactions({ direction, medium })
  const settle = useWrite(({ id, status }: { id: string; status: 'CLEARED' | 'BOUNCED' }) => api.patch(`/transactions/${encodeURIComponent(id)}`, { status }))
  return (
    <>
      {settle.isError && <ErrorNote text={errorText(settle.error)} />}
      <div className="row-wrap" style={{ margin: '8px 0 12px' }}>
        <select className="select" style={{ width: 'auto' }} value={direction} onChange={(e) => setDirection(e.target.value)} aria-label={t('bookPage.directionAria')}>
          <option value="">{t('bookPage.all')}</option><option value="IN">{t('bookPage.only', { label: t('book.ledgerIn') })}</option><option value="OUT">{t('bookPage.only', { label: t('book.ledgerOut') })}</option>
        </select>
        <select className="select" style={{ width: 'auto' }} value={medium} onChange={(e) => setMedium(e.target.value)} aria-label={t('common.medium')}>
          <option value="">{t('bookPage.anyMedium')}</option>{['UPI', 'NEFT', 'RTGS', 'IMPS', 'CASH', 'CHEQUE'].map((m) => <option key={m}>{m}</option>)}
        </select>
        <span className="spacer" />
        <button className="btn btn-secondary" onClick={() => ui.openPayment({})}>{t('common.recordPayment')}</button>
        <a className="btn btn-quiet" href="/api/export/transactions.csv">{t('bookPage.exportCsv')}</a>
      </div>
      {tx.isLoading && <SkeletonRows />}
      {tx.isError && <ErrorNote text={errorText(tx.error)} />}
      {tx.data && (
        <div className="table-wrap" style={{ maxHeight: 520, overflowY: 'auto' }} tabIndex={0} role="region" aria-label={t('bookPage.tableAria')}>
          <table className="table cards">
            <thead style={{ position: 'sticky', top: 0, background: 'var(--ground)' }}>
              <tr>
                <th>{t('common.date')}</th><th>{t('common.party')}</th><th>{t('common.details')}</th><th>{t('common.medium')}</th><th>{t('common.ref')}</th>
                <th className="money money-first">{t('book.ledgerIn')}</th><th className="money">{t('book.ledgerOut')}</th><th className="money">{t('common.balance')}</th>
              </tr>
            </thead>
            <tbody>
              {tx.data.rows.map((r) => (
                <tr key={r.id}>
                  <td className="mono nowrap c-note">{shortDate(r.date)} <span className="faint">{r.date.slice(2, 4)}</span></td>
                  <td className="truncate c-main" style={{ maxWidth: 220 }}>{r.party_name ?? <span className="no-name">{r.details}</span>}</td>
                  <td className={r.status === 'PENDING' ? 'small c-wide' : 'small truncate c-wide'} style={{ maxWidth: r.status === 'PENDING' ? 320 : 220 }}>{r.details}{r.status === 'PENDING' && <> <Status tone="wait">{t('bookPage.pending')}</Status>{' '}
                    <button className="btn btn-sm btn-secondary" disabled={settle.isPending} aria-label={`Mark the pending ${r.medium.toLowerCase()} ${r.direction === 'IN' ? 'from' : 'to'} ${r.party_name ?? 'this party'} as cleared`}
                      onClick={() => settle.mutate({ id: r.id, status: 'CLEARED' })}>{t('bookPage.cleared')}</button>{' '}
                    <button className="btn btn-sm btn-quiet" disabled={settle.isPending} aria-label={`Mark the pending ${r.medium.toLowerCase()} ${r.direction === 'IN' ? 'from' : 'to'} ${r.party_name ?? 'this party'} as bounced`}
                      onClick={() => settle.mutate({ id: r.id, status: 'BOUNCED' })}>{t('bookPage.bounced')}</button></>}{r.status === 'BOUNCED' && <> <Status tone="out">{t('bookPage.bounced')}</Status></>}</td>
                  <td className="small" data-l={t('common.medium')}>{r.medium}</td>
                  <td className="mono small faint c-hide">{r.reference ? `${r.reference.slice(0, 6)}…` : '·'}</td>
                  <td className={`money money-first amt-in ${r.direction === 'IN' ? 'c-amt' : 'c-hide'}`}>{r.direction === 'IN' ? rupees(r.amount_paise) : ''}</td>
                  <td className={`money amt-pay ${r.direction === 'OUT' ? 'c-amt' : 'c-hide'}`}>{r.direction === 'OUT' ? rupees(r.amount_paise) : ''}</td>
                  <td className="money" data-l={t('common.balance')}>{rupees(r.balance_paise)}</td>
                </tr>
              ))}
            </tbody>
            <tfoot>
              <tr>
                <td colSpan={5} className="right small muted">{t('money.totals', { count: tx.data.count })}</td>
                <td className="money money-first"><span>{rupees(tx.data.totals.in_paise)}</span></td>
                <td className="money"><span>{rupees(tx.data.totals.out_paise)}</span></td>
                <td />
              </tr>
            </tfoot>
          </table>
        </div>
      )}
    </>
  )
}
