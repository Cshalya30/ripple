// Brand art for rebrand builds: the mark, the three devices and the login hero. Geometry lives in devices.ts.
// Everything here is decorative (aria-hidden) and sits only on DARK grounds or as an icon.
import { useEffect, useId, useRef } from 'react'
import type { Brand } from './brand'
import { boardDevice, guillocheDevice, MARK, tideDevice } from './devices'

type Direction = Exclude<Brand, 'legacy'>

/** The flute mark: a fluted medium between two liners. Uses currentColor, so it works on any ground. */
export function BrandMark({ size = 22, title }: { size?: number; title?: string }) {
  return (
    <svg width={size} height={size} viewBox={MARK.viewBox} role={title ? 'img' : undefined} aria-label={title} aria-hidden={title ? undefined : true}>
      {MARK.liners.map((d) => <path key={d} d={d} fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />)}
      <path d={MARK.flute} fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinejoin="round" />
    </svg>
  )
}

const A = /* @__PURE__ */ boardDevice(640, 260)
const B = /* @__PURE__ */ tideDevice(640, 340)
const C = /* @__PURE__ */ guillocheDevice(320, 12)

/** Plays the device once on first view, unless the owner prefers reduced motion, is on Save-Data or a small device. */
function usePlayOnce() {
  const ref = useRef<SVGSVGElement>(null)
  useEffect(() => {
    const el = ref.current
    const nav = navigator as Navigator & { connection?: { saveData?: boolean }; deviceMemory?: number }
    if (!el || matchMedia('(prefers-reduced-motion: reduce)').matches || nav.connection?.saveData || (nav.deviceMemory ?? 4) < 4) return
    el.querySelectorAll<SVGPathElement>('.draw').forEach((p) => p.style.setProperty('--len', String(Math.ceil(p.getTotalLength()))))
    el.classList.add('is-playing')
  }, [])
  return ref
}

export function BrandDevice({ brand, className = '' }: { brand: Direction; className?: string }) {
  const ref = usePlayOnce()
  const uid = useId().replace(/:/g, '')
  if (brand === 'A') {
    return (
      <svg ref={ref} className={`r-device ${className}`} viewBox={A.viewBox} aria-hidden="true">
        <rect className="fade" x="0" y={A.linerTop.y} width="640" height={A.linerTop.h} fill="currentColor" opacity=".85" />
        <rect className="fade" x="0" y={A.linerBottom.y} width="640" height={A.linerBottom.h} fill="currentColor" opacity=".85" />
        <path className="ln draw" d={A.flute} style={{ strokeWidth: 2.4, opacity: 0.5 }} />
        <path className="ln sig draw" d={A.hot} style={{ strokeWidth: 3.2, ['--i' as string]: 3 }} />
      </svg>
    )
  }
  if (brand === 'B') {
    return (
      <svg ref={ref} className={`r-device ${className}`} viewBox={B.viewBox} aria-hidden="true">
        <path className="ln faint draw" d={B.wave} style={{ strokeWidth: 2.4 }} />
        {B.arcs.map((arc, i) => (
          <path key={arc.d} className="ln sig ring" d={arc.d} style={{ strokeWidth: 2.6 - i * 0.35, opacity: arc.opacity, transformOrigin: `${B.cx}px ${B.cy}px`, ['--i' as string]: i + 3 }} />
        ))}
        <circle className="fill-sig pop" cx={B.cx} cy={B.cy} r="6" style={{ ['--i' as string]: 2 }} />
      </svg>
    )
  }
  return (
    <svg ref={ref} className={`r-device r-device--seal ${className}`} viewBox={C.viewBox} aria-hidden="true">
      <defs>
        <path id={`g${uid}`} d={C.ring} />
        <path id={`gi${uid}`} d={C.inner} />
      </defs>
      <path className="ln fade" d={C.rim} style={{ opacity: 0.55 }} />
      <path className="ln faint" d={C.rimInner} />
      {C.rotations.map((r) => <use key={r} href={`#g${uid}`} className="ln faint" transform={`rotate(${r} ${C.center} ${C.center})`} />)}
      <use href={`#g${uid}`} className="ln sig" style={{ strokeWidth: 2.2 }} />
      {C.rotations.slice(0, 6).map((r) => <use key={r} href={`#gi${uid}`} className="ln faint" transform={`rotate(${r} ${C.center} ${C.center})`} />)}
    </svg>
  )
}

/** The login hero: grainy gradient, the device and one sentence. No numbers or forms sit on the effect. */
export function LoginHero({ brand }: { brand: Direction }) {
  return (
    <aside className="r-grain rb-login-hero" aria-label="Ripple">
      <div className="rb-login-hero-mark"><BrandMark size={28} /><span>ripple</span></div>
      <p className="rb-login-hero-line">Know the day money runs short, and the one move that fixes it.</p>
      <BrandDevice brand={brand} className="rb-login-hero-art" />
    </aside>
  )
}
