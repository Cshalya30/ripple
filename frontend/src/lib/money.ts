/**
 * Rebrand money text (rebrand-kit PROMPT 02 §5, run_C_design.md §B.4). Paise in, text out.
 * - Always en-IN grouping (₹1,45,000), whatever the UI language: kn-IN and others fall back to Western grouping.
 * - Western digits, no compact notation, no "k". Whole rupees (paise rounded half away from zero).
 * - Negatives use the true minus U+2212; the caller adds the word ("Short by ₹1,39,550", "Out ₹38,000").
 * The shared table fixtures/inr_cases.json is checked here and by backend/app/format_inr.py (the Python twin).
 */
export const MINUS = '−'

const INR = /* @__PURE__ */ new Intl.NumberFormat('en-IN', {
  style: 'currency',
  currency: 'INR',
  maximumFractionDigits: 0,
  minimumFractionDigits: 0,
  numberingSystem: 'latn',
})

export type MoneyLang = 'en' | 'kn' | 'hi' | 'ta'

const WORDS: Record<MoneyLang, { lakh: string; crore: string }> = {
  en: { lakh: 'lakh', crore: 'crore' },
  kn: { lakh: 'ಲಕ್ಷ', crore: 'ಕೋಟಿ' },
  hi: { lakh: 'लाख', crore: 'करोड़' },
  ta: { lakh: 'லட்சம்', crore: 'கோடி' },
}

function checkPaise(paise: number): void {
  if (!Number.isSafeInteger(paise)) throw new RangeError(`money: paise must be a safe integer, got ${paise}`)
}

/** Whole rupees from paise, rounding half away from zero, without floating-point division. */
function wholeRupees(absPaise: number): number {
  return Math.floor((absPaise + 50) / 100)
}

/** ₹1,45,000 · −₹1,39,550 · +₹50,000 (sign: true). */
export function formatPaise(paise: number, opts: { sign?: boolean } = {}): string {
  checkPaise(paise)
  const rupees = wholeRupees(Math.abs(paise))
  const body = INR.format(rupees)
  if (paise < 0 && rupees > 0) return MINUS + body
  if (opts.sign && paise > 0 && rupees > 0) return '+' + body
  return body
}

/**
 * ₹1.39 lakh · ₹2.4 crore · ₹38,000 (below one lakh the full figure is clearer than a word).
 * Two decimals at most, truncated, so a word never overstates: always show the exact figure alongside a shortfall.
 */
export function formatLakhWords(paise: number, lang: MoneyLang = 'en'): string {
  checkPaise(paise)
  const words = WORDS[lang] ?? WORDS.en
  const abs = Math.abs(paise)
  const LAKH = 100_000_00   // ₹1,00,000 in paise
  const CRORE = 100 * LAKH
  let body: string
  if (abs >= CRORE) body = `₹${hundredths(abs, CRORE)} ${words.crore}`
  else if (abs >= LAKH) body = `₹${hundredths(abs, LAKH)} ${words.lakh}`
  else return formatPaise(paise)
  return paise < 0 ? MINUS + body : body
}

/** abs / unit truncated to two decimals, trailing zeros dropped: 1.3955 → "1.39", 2.40 → "2.4", 3.00 → "3". */
function hundredths(abs: number, unit: number): string {
  const h = Math.floor((abs * 100) / unit)   // integers only: abs ≤ 2^53 / 100 is far above any real balance
  const whole = Math.floor(h / 100)
  const frac = h % 100
  if (frac === 0) return INR.format(whole).replace('₹', '')
  return `${INR.format(whole).replace('₹', '')}.${String(frac).padStart(2, '0').replace(/0$/, '')}`
}
