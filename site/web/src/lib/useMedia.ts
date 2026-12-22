import { useEffect, useLayoutEffect, useState } from 'react'

export const PHONE = '(max-width:760px)', MID = '(max-width:1080px)', CALM = '(prefers-reduced-motion:reduce)'
const useBeforePaint = typeof window === 'undefined' ? useEffect : useLayoutEffect

/** null until the page is in the browser, because the drawing depends on the screen size. */
export function useScreen() {
  const [screen, set] = useState<{ phone: boolean; mid: boolean } | null>(null)
  useBeforePaint(() => {
    const p = matchMedia(PHONE), m = matchMedia(MID), read = () => set({ phone: p.matches, mid: m.matches })
    read(); p.addEventListener('change', read); m.addEventListener('change', read)
    return () => { p.removeEventListener('change', read); m.removeEventListener('change', read) }
  }, [])
  return screen
}
export const calm = () => matchMedia(CALM).matches
export { useBeforePaint }
