import { useEffect } from 'react'
import { useLocation } from 'react-router-dom'

/** Opens a page at the part named in the address, once that part has loaded. `names` maps the short name in a link to the id on the page. */
export function useAnchor(ready: boolean, names: Record<string, string> = {}) {
  const { hash, key } = useLocation()
  useEffect(() => {
    if (!ready || !hash) return
    const asked = decodeURIComponent(hash.slice(1))
    const id = requestAnimationFrame(() => document.getElementById(names[asked] ?? asked)?.scrollIntoView({ block: 'start' }))
    return () => cancelAnimationFrame(id)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [ready, hash, key])
}
