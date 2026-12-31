import { Command } from 'cmdk'
import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { FEATURES } from '../lib/features'
import { rupees } from '../lib/format'
import { isFinance } from '../lib/roles'
import { useOpenFeature } from '../lib/openFeature'
import { useParties } from '../lib/queries'
import { useUI } from '../lib/store'
import type { Me } from '../lib/types'
import { Glyph } from './Glyph'

export function CommandPalette({ me }: { me: Me }) {
  const ui = useUI()
  const { t } = useTranslation()
  const [query, setQuery] = useState('')
  const finance = isFinance(me.user.role)
  const customers = useParties('CUSTOMER', finance && ui.commandOpen)
  const suppliers = useParties('SUPPLIER', finance && ui.commandOpen)
  const open = useOpenFeature(finance && ui.commandOpen)
  if (!ui.commandOpen) return null
  const close = () => { ui.setCommandOpen(false); setQuery('') }
  const payMatch = query.match(/^\s*pay\s+(\S.*)$/i)
  const parties = finance ? [...(customers.data?.parties ?? []), ...(suppliers.data?.parties ?? [])] : []

  return (
    <>
      <div className="overlay" onClick={close} />
      <Command label="Search" loop onKeyDown={(e) => e.key === 'Escape' && close()}>
        <span className="cmdk-prompt">›</span>
        <Command.Input autoFocus value={query} onValueChange={setQuery} placeholder="A name, or what you want to do" />
        <Command.List>
          <Command.Empty>No match. Try a buyer's name, or a word like stock or bank.</Command.Empty>
          {finance && payMatch && (
            <Command.Group heading="Actions">
              {parties.filter((p) => p.name.toLowerCase().includes(payMatch[1].trim().toLowerCase())).slice(0, 5).map((p) => (
                <Command.Item key={p.id} value={`pay ${p.name}`} onSelect={() => { ui.openPayment({ partyId: p.id, direction: p.kind === 'CUSTOMER' ? 'IN' : 'OUT' }); close() }}>
                  <Glyph name={p.kind === 'CUSTOMER' ? 'CASH_RECEIPT' : 'SUPPLIER_PAYMENT'} />
                  {p.kind === 'CUSTOMER' ? `Record payment from ${p.name}` : `Pay ${p.name}`}
                </Command.Item>
              ))}
            </Command.Group>
          )}
          {FEATURES.map(({ g, items }) => (
            <Command.Group key={g} heading={t(`p.g_${g}`)}>
              {items.filter((f) => (finance || !f.money) && f.k !== 'search' && open(f.to)).map((f) => (
                <Command.Item key={f.k} value={`${t(`f.${f.k}` as 'f.today')} ${f.k} ${f.line}`} onSelect={() => { close(); open(f.to)?.() }}>
                  <span className="grow">{t(`f.${f.k}` as 'f.today')}</span>{f.built && <span className="faint">{t('p.built')}</span>}
                </Command.Item>
              ))}
            </Command.Group>
          ))}
          {finance && !payMatch && parties.length > 0 && (
            <Command.Group heading="Buyers and suppliers">
              {parties.map((p) => (
                <Command.Item key={p.id} value={`${p.name} ${p.city ?? ''}`} onSelect={() => { ui.openParty(p.id); close() }}>
                  <Glyph name={p.kind === 'CUSTOMER' ? 'CUSTOMER' : 'SUPPLIER'} />
                  <span className="grow truncate">{p.name}<span className="faint"> · {p.city}</span></span>
                  <span className={`amt ${p.kind === 'CUSTOMER' ? 'amt-in' : 'amt-pay'}`}>{rupees(p.kind === 'CUSTOMER' ? p.outstanding_paise : -p.outstanding_paise, { sign: true })}</span>
                </Command.Item>
              ))}
            </Command.Group>
          )}
        </Command.List>
      </Command>
    </>
  )
}
