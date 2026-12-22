// The brand switch. vite.config.ts reads VITE_BRAND and defines __BRAND__ as a string literal at build time, so a
// legacy build contains no rebrand code at all: `if (__BRAND__ !== 'legacy')` folds to `if (false)` and the bundler
// drops the branch and its dynamic imports.
// legacy = the pre-rebrand UI, pixel for pixel (checked by e2e/legacy-lock.mjs). A/B/C = rebrand directions
// (rebrand-kit/reference/research/08_committee_verdict.md): A Kraft Board, B Tide & Tangerine, C Saffron Ledger.

export type Brand = 'legacy' | 'A' | 'B' | 'C'

export function parseBrand(raw: string | undefined): Brand {
  const value = (raw ?? '').trim().toUpperCase()
  return value === 'A' || value === 'B' || value === 'C' ? value : 'legacy'
}

export const BRAND: Brand = __BRAND__

export function isRebrand(): boolean {
  return BRAND !== 'legacy'
}
