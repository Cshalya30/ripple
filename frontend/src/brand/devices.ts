// Brand device geometry: pure functions that return SVG path data. The app (/login hero, /_brand), the site and the
// deck exports draw from these, so every surface uses one drawing. No DOM, no randomness; deterministic output.
//
// A  Kraft Board        — a single-wall board cross-section: two liners, a fluted medium whose crests touch both
//                          liners (run_C §B.2), one flute cell picked out in SIGNATURE.
// B  Tide & Tangerine   — the same flute as a wave; its last crest opens into concentric arcs (a payment's ripple).
// C  Saffron Ledger     — a guilloche: one modulated ring, rotated copies, inside a scalloped (fluted) rim.

const f = (n: number) => (Math.round(n * 100) / 100).toString()

/** The mark (24×24): flute between two liners. Crest/trough meet the liners exactly (stroke 1.5). */
export const MARK = {
  viewBox: '0 0 24 24',
  liners: ['M2 6.25H22', 'M2 17.75H22'],
  flute: 'M2 12C3.4 4.6 5.6 4.6 7 12S10.6 19.4 12 12 15.6 4.6 17 12 20.6 19.4 22 12',
} as const

/** A flute (sinusoid) from x0 to x1: crest at mid-amp, trough at mid+amp, `period` px per full wave. */
export function flutePath(x0: number, x1: number, mid: number, amp: number, period: number, phase = 0): string {
  // Each half-wave is one cubic whose control points give a close sine fit (k = 0.3642 of the half period).
  const half = period / 2
  const k = 0.3642 * half
  let x = x0
  let up = phase % 2 === 0
  let d = `M${f(x0)} ${f(mid)}`
  while (x < x1 - 0.01) {
    if (x1 - x < half - 0.01) {
      // a partial last hump ends on its extreme (the crest a ripple can open from), as a quarter sine
      const q = x1 - x
      const e = up ? mid - amp : mid + amp
      d += `C${f(x + q * 0.36)} ${f(mid + (e - mid) * 0.56)} ${f(x + q * 0.68)} ${f(e)} ${f(x1)} ${f(e)}`
      break
    }
    const nx = x + half
    // a cubic with both control points at height h peaks at 3/4 h, so overshoot by 4/3 to touch the liner exactly
    const y = up ? mid - (amp * 4) / 3 : mid + (amp * 4) / 3
    // a cubic hump from mid to mid via the extreme (rounded crest like a real flute)
    d += `C${f(x + k)} ${f(y)} ${f(nx - k)} ${f(y)} ${f(nx)} ${f(mid)}`
    x = nx
    up = !up
  }
  return d
}

/** Device A: board cross-section across the full width. */
export function boardDevice(width = 640, height = 260) {
  const top = height * 0.3
  const bottom = height * 0.78
  const liner = 7
  const mid = (top + liner + bottom) / 2
  const amp = (bottom - top - liner) / 2
  const period = 96
  const flute = flutePath(0, width, mid, amp, period)
  // the highlighted cell: one full flute, two-thirds of the way across
  const cell = Math.floor((width * 0.62) / period) * period
  const hot = flutePath(cell, cell + period, mid, amp, period)
  return {
    viewBox: `0 0 ${width} ${height}`,
    linerTop: { y: top, h: liner },
    linerBottom: { y: bottom, h: liner },
    flute,
    hot,
    hotX: cell + period / 4,
    hotY: mid - amp,
  }
}

/** Device B: a flute wave whose last crest opens into concentric arcs. */
export function tideDevice(width = 640, height = 340, rings = 4) {
  const mid = height * 0.72
  const amp = 34
  const period = 128
  // end exactly on a crest (a quarter period into a wave), a little past the middle
  const crestX = Math.floor((width * 0.55) / period) * period + period / 4
  const wave = flutePath(0, crestX, mid, amp, period)
  const cx = crestX
  const cy = mid - amp
  const arcs = Array.from({ length: rings }, (_, i) => {
    const r = 40 + i * 52
    // an open arc, from straight back along the wave (180°) over the top to 0° and a little past, so it reads as
    // a ripple spreading from the crest rather than a closed target
    const a0 = Math.PI * 1.02
    const a1 = Math.PI * -0.12
    const p = (a: number) => `${f(cx + r * Math.cos(a))} ${f(cy - r * Math.sin(a))}`
    return { d: `M${p(a0)}A${r} ${r} 0 0 1 ${p(a1)}`, opacity: 1 - i * 0.2 }
  })
  return { viewBox: `0 0 ${width} ${height}`, wave, arcs, cx, cy }
}

/** Device C: guilloche ring (one modulated path, rotated copies) inside a scalloped flute rim. */
export function guillocheDevice(size = 320, copies = 12) {
  const c = size / 2
  const ring = (R: number, a: number, k: number, steps = 360) => {
    let d = ''
    for (let i = 0; i <= steps; i++) {
      const t = (i / steps) * Math.PI * 2
      const r = R + a * Math.sin(k * t)
      d += `${i ? 'L' : 'M'}${f(c + r * Math.cos(t))} ${f(c + r * Math.sin(t))}`
    }
    return d + 'Z'
  }
  const scallop = (R: number, depth: number, n: number, steps = 720) => {
    let d = ''
    for (let i = 0; i <= steps; i++) {
      const t = (i / steps) * Math.PI * 2
      const r = R - depth * (1 - Math.abs(Math.sin((n * t) / 2)))
      d += `${i ? 'L' : 'M'}${f(c + r * Math.cos(t))} ${f(c + r * Math.sin(t))}`
    }
    return d + 'Z'
  }
  return {
    viewBox: `0 0 ${size} ${size}`,
    center: c,
    ring: ring(size * 0.27, size * 0.07, 7),
    inner: ring(size * 0.15, size * 0.025, 14),
    rim: scallop(size * 0.47, size * 0.03, 36),
    rimInner: `M${f(c + size * 0.405)} ${f(c)}A${f(size * 0.405)} ${f(size * 0.405)} 0 1 1 ${f(c - size * 0.405)} ${f(c)}A${f(size * 0.405)} ${f(size * 0.405)} 0 1 1 ${f(c + size * 0.405)} ${f(c)}Z`,
    rotations: Array.from({ length: copies }, (_, i) => (360 / copies) * i),
  }
}
