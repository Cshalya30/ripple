// Rebrand theme: Ledger (light, default) or Night (opt-in), stored on this device under its own key. The legacy
// account preference defaults to "night" for everyone, so it is deliberately not used by rebrand builds.
// Side-effect free, so components can import it without pulling brand CSS into a legacy bundle.
export const THEME_KEY = 'ripple-rebrand-theme'

export type RebrandTheme = 'ledger' | 'night'

export function readTheme(): RebrandTheme {
  try {
    return localStorage.getItem(THEME_KEY) === 'night' ? 'night' : 'ledger'
  } catch {
    return 'ledger'
  }
}

export function applyTheme(theme: RebrandTheme = readTheme()): void {
  const root = document.documentElement
  root.dataset.rbTheme = theme
  const meta = document.querySelector('meta[name="theme-color"]')
  const color = getComputedStyle(root).getPropertyValue(theme === 'night' ? '--bg-paper' : '--theme-color').trim()
  if (meta && color) meta.setAttribute('content', color)
}

export function setTheme(theme: RebrandTheme): void {
  try { localStorage.setItem(THEME_KEY, theme) } catch { /* private mode: applies for this visit only */ }
  applyTheme(theme)
}
