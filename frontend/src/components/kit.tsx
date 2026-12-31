import { AnimatePresence, animate, motion, useMotionValue, useReducedMotion, useTransform } from 'motion/react'
import { useEffect, useRef, useState, type KeyboardEvent, type PointerEvent, type ReactNode } from 'react'
import { rupees } from '../lib/format'

/** Timing: 100 ms to answer a press, 200 to 300 ms for a change of place, and leaving is quicker than arriving. */
export const EASE = [0.23, 1, 0.32, 1] as const
export const SPRING = { type: 'spring', bounce: 0.12, duration: 0.36 } as const

/** The person's own setting counts as much as the computer's. */
export function useCalm(): boolean {
  const system = useReducedMotion()
  return !!system || (typeof document !== 'undefined' && document.documentElement.dataset.motion === 'reduce')
}

/** A word that changes in place. */
export function Swap({ id, children }: { id: string; children: ReactNode }) {
  if (useCalm()) return <span className="swap">{children}</span>
  return (
    <span className="swap"><AnimatePresence mode="popLayout" initial={false}>
      <motion.span key={id} initial={{ opacity: 0, y: 9 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -9, transition: { duration: 0.12 } }} transition={{ duration: 0.2, ease: EASE }}>{children}</motion.span>
    </AnimatePresence></span>
  )
}

/** An amount that counts to its new value. Whole rupees while it moves, the exact figure when it stops. */
export function Money({ paise }: { paise: number }) {
  const calm = useCalm()
  const at = useRef(paise)
  const [shown, setShown] = useState(paise)
  useEffect(() => {
    if (at.current === paise) return
    const run = animate(at.current, paise, { duration: calm ? 0 : 0.42, ease: EASE, onUpdate: (v) => { at.current = v; setShown(Math.round(v / 100) * 100) }, onComplete: () => { at.current = paise; setShown(paise) } })
    return () => run.stop()
  }, [paise, calm])
  return <>{rupees(shown)}</>
}

/** Press and hold, for the things that change the plan. Works with the mouse, a finger, and Enter or Space. */
export function Hold({ children, onDone, disabled }: { children: string; onDone: () => void; disabled?: boolean }) {
  const p = useMotionValue(0)
  const seen = useTransform(p, [0, 0.02], [0, 1])
  const run = useRef<ReturnType<typeof animate> | null>(null)
  const stop = () => { if (!run.current) return; run.current.stop(); run.current = null; animate(p, 0, { duration: 0.18 }) }
  const start = () => { if (!run.current && !disabled) run.current = animate(p, 1, { duration: 0.7, ease: 'linear', onComplete: () => { run.current = null; p.set(0); onDone() } }) }
  useEffect(() => { window.addEventListener('blur', stop); return () => { window.removeEventListener('blur', stop); run.current?.stop() } }, []) // eslint-disable-line
  const key = (e: KeyboardEvent) => { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); if (!e.repeat) start() } }
  const move = (e: PointerEvent) => { const r = e.currentTarget.getBoundingClientRect(); if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) stop() }
  return (
    <button type="button" className="go hold" disabled={disabled} onPointerDown={(e) => { if (e.button) return; e.currentTarget.setPointerCapture(e.pointerId); start() }} onPointerUp={stop} onPointerCancel={stop} onPointerMove={move}
      onKeyDown={key} onKeyUp={stop} onBlur={stop} onContextMenu={(e) => e.preventDefault()}>
      <motion.i className="fill" style={{ scaleX: p }} />
      <svg width="22" height="22" viewBox="0 0 22 22" fill="none" stroke="currentColor" strokeWidth="2.2" aria-hidden="true"><circle cx="11" cy="11" r="8.5" opacity=".28" /><motion.circle cx="11" cy="11" r="8.5" strokeLinecap="round" transform="rotate(-90 11 11)" style={{ pathLength: p, opacity: seen }} /></svg>
      <span>{children}</span>
    </button>
  )
}
