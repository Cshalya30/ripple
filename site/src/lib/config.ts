// Site settings that only the founders can decide. Each comes from an environment variable (set in Cloudflare Pages),
// so nothing here is invented. Unset values fall back to honest copy, never to placeholders that look real.
const env = import.meta.env

export type Direction = 'A' | 'B' | 'C'
const raw = String(env.PUBLIC_BRAND ?? 'A').trim().toUpperCase()
export const BRAND: Direction = raw === 'B' || raw === 'C' ? raw : 'A'

/** Founders' WhatsApp number, digits with country code (e.g. 9198XXXXXXXX). The CTA opens a chat; the site stores nothing. */
export const WHATSAPP = String(env.PUBLIC_WHATSAPP ?? '').replace(/\D/g, '')
/** The running app, for the demo fallback and the CA sample. */
export const APP_URL = String(env.PUBLIC_APP_URL ?? '').replace(/\/+$/, '')
/** Contact email for /about and the privacy grievance line. */
export const CONTACT_EMAIL = String(env.PUBLIC_CONTACT_EMAIL ?? '').trim()
/** Monthly price in rupees once decided (e.g. "1,499"). Unset: the pilot line. */
export const PRICE = String(env.PUBLIC_PRICE ?? '').trim()

export const NAMES: Record<Direction, string> = { A: 'Kraft Board', B: 'Tide & Tangerine', C: 'Saffron Ledger' }

export function whatsappLink(text: string): string | null {
  return WHATSAPP.length >= 10 ? `https://wa.me/${WHATSAPP}?text=${encodeURIComponent(text)}` : null
}
