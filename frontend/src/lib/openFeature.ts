import { useNavigate } from 'react-router-dom'
import { useAnswers, useParties } from './queries'
import { useUI } from './store'

/** Opens any link from lib/features.ts. A link that starts with `do:` opens a window; one that has nothing to open yet is undefined. */
export function useOpenFeature(finance: boolean): (to: string) => (() => void) | undefined {
  const ui = useUI()
  const navigate = useNavigate()
  const buyers = useParties('CUSTOMER', finance).data?.parties ?? []
  const answers = useAnswers(finance).data
  const buyer = [...buyers].filter((p) => p.outstanding_paise > 0).sort((a, b) => b.days_overdue - a.days_overdue)[0]
  const bill = answers?.state === 'OVER' ? answers.answers.chase.bills[0]?.invoice_id : undefined
  const act: Record<string, (() => void) | undefined> = {
    'do:remind': buyer && (() => ui.openComposer({ partyId: buyer.id, intent: 'reminder' })),
    'do:call': bill ? () => ui.openVoiceCall(bill) : undefined,
    'do:party': buyer && (() => ui.openParty(buyer.id)),
    'do:payment': () => ui.openPayment({}),
    'do:search': () => ui.setCommandOpen(true),
    'do:alerts': () => document.getElementById('alerts-button')?.click(),
  }
  return (to) => (to.startsWith('do:') ? act[to] : () => navigate(to))
}
