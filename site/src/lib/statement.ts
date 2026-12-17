// Illustrative stock statement and drawing power for one box unit, shown on the home page (section 5) and /for-ca.
// Every total is computed here from integer paise, so the printed lines always add up. Margins vary by bank; these are
// common examples (25% on paid stock, 40% on receivables up to 90 days), labelled "Illustrative" wherever shown.
import { formatPaise } from '../../../frontend/src/lib/money'

const L = 100_000_00 // ₹1,00,000 in paise

const rawMaterial = Math.round(18.4 * L)
const wip = Math.round(3.2 * L)
const finished = Math.round(6.9 * L)
const creditors = Math.round(9.1 * L)
const receivables = Math.round(22.6 * L)
const sanctioned = 30 * L
const outstanding = Math.round(26.4 * L)
const STOCK_MARGIN = 25
const DEBTOR_MARGIN = 40

const stock = rawMaterial + wip + finished
const paidStock = stock - creditors
const stockDp = (paidStock * (100 - STOCK_MARGIN)) / 100
const debtorDp = (receivables * (100 - DEBTOR_MARGIN)) / 100
const drawingPower = stockDp + debtorDp
const available = Math.min(drawingPower, sanctioned)
const headroom = available - outstanding

export type Row = { label: string; value: string; kind?: 'sub' | 'total' | 'grand' }

export const STATEMENT: { asOn: string; rows: Row[]; headroom: string } = {
  asOn: 'As on 31 Dec',
  rows: [
    { label: 'Raw material (kraft reels, gum, ink)', value: formatPaise(rawMaterial) },
    { label: 'Work in progress', value: formatPaise(wip) },
    { label: 'Finished boxes', value: formatPaise(finished) },
    { label: 'Total stock', value: formatPaise(stock), kind: 'sub' },
    { label: 'Less: unpaid suppliers', value: formatPaise(-creditors) },
    { label: 'Paid stock', value: formatPaise(paidStock), kind: 'sub' },
    { label: `Drawing power on stock (${STOCK_MARGIN}% margin)`, value: formatPaise(stockDp) },
    { label: `Receivables up to 90 days`, value: formatPaise(receivables) },
    { label: `Drawing power on receivables (${DEBTOR_MARGIN}% margin)`, value: formatPaise(debtorDp) },
    { label: 'Drawing power', value: formatPaise(drawingPower), kind: 'total' },
    { label: 'Sanctioned CC limit', value: formatPaise(sanctioned) },
    { label: 'Available limit (lower of the two)', value: formatPaise(available) },
    { label: 'Used today', value: formatPaise(outstanding) },
    { label: 'Headroom today', value: formatPaise(headroom), kind: 'grand' },
  ],
  headroom: formatPaise(headroom),
}

// Exported for the unit check in scripts/check-claims.mjs: the statement must add up.
export const _check = { stock, paidStock, stockDp, debtorDp, drawingPower, available, headroom }
