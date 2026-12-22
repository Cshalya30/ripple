// Drawing on the wall and on paper: paths, and the painted edge that is the bank limit.
export const line = (points: (string | number)[][]) => points.map((q, i) => (i ? 'L' : 'M') + q).join(' ')

/** The dark edge of the green paint is the bank limit, so its name is painted on the edge: x, y of the edge, letter size, lettering colour. */
export function edge(x: number, y: number, f: number, fill: string) {
  const w = f * 8.9, h = f * 0.78
  return `<path d="M${x} ${y - h}L${x + w * 0.55} ${y - h * 1.04}L${x + w} ${y - h * 0.98}L${x + w * 0.996} ${y + h}L${x + w * 0.4} ${y + h * 1.05}L${x + 1} ${y + h}Z" fill="#0B2E22"/><text x="${x + f * 0.52}" y="${y + f * 0.34}" font-size="${f}" font-weight="700" textLength="${f * 7.86}" lengthAdjust="spacingAndGlyphs" fill="${fill}">Bank limit ₹40,00,000</text>`
}

/** Moves a line of figures to a new one, a little less each frame. Returns a way to stop it. */
export function glide(from: number[], to: number[], pace: number, draw: (v: number[]) => void) {
  let id = 0, t0 = performance.now(), now = from
  const go = (t: number) => {
    const k = 1 - Math.exp(-(t - t0) / pace); t0 = t
    let far = 0
    now = now.map((v, i) => { const n = v + (to[i] - v) * k; far = Math.max(far, Math.abs(to[i] - n)); return n })
    if (far < 400) return draw(to)
    draw(now); id = requestAnimationFrame(go)
  }
  id = requestAnimationFrame(go)
  return () => cancelAnimationFrame(id)
}
