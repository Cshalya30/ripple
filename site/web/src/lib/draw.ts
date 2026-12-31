// Lines on the charts.
export const line = (points: (string | number)[][]) => points.map((q, i) => (i ? 'L' : 'M') + q).join(' ')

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
