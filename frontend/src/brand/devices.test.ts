import { describe, expect, it } from 'vitest'
import { boardDevice, flutePath, guillocheDevice, tideDevice } from './devices'

/** Every cubic segment of a path as [start, c1, c2, end] points. */
function cubics(d: string): number[][][] {
  const nums = (s: string) => s.trim().split(/[\s,]+/).map(Number)
  const [, mx, my] = d.match(/^M([-\d.]+) ([-\d.]+)/)!.map(Number)
  let start = [mx, my]
  return [...d.matchAll(/C([^CM]+)/g)].map((m) => {
    const n = nums(m[1])
    const seg = [start, [n[0], n[1]], [n[2], n[3]], [n[4], n[5]]]
    start = [n[4], n[5]]
    return seg
  })
}
const at = (s: number[][], t: number, k: 0 | 1) =>
  (1 - t) ** 3 * s[0][k] + 3 * (1 - t) ** 2 * t * s[1][k] + 3 * (1 - t) * t ** 2 * s[2][k] + t ** 3 * s[3][k]

describe('brand devices', () => {
  it('A: every flute crest and trough touches a liner (run_C §B.2)', () => {
    const a = boardDevice(640, 260)
    const top = a.linerTop.y + a.linerTop.h
    const bottom = a.linerBottom.y
    const segs = cubics(a.flute)
    const full = segs.filter((s) => Math.abs(s[3][0] - s[0][0] - 48) < 0.01)   // whole humps (half of a 96 px period)
    const edge = segs.filter((s) => !full.includes(s))                        // a partial hump at the right edge
    const touches = (y: number) => Math.min(Math.abs(y - top), Math.abs(y - bottom)) < 0.02
    expect(full.length).toBeGreaterThan(10)
    for (const s of full) expect(touches(at(s, 0.5, 1))).toBe(true)          // a full hump peaks at its midpoint
    for (const s of edge) expect(touches(s[3][1])).toBe(true)                // a partial one ends on its extreme
  })
  it('B: the wave ends exactly on a crest, where the rings are centred', () => {
    const b = tideDevice(640, 340)
    const last = cubics(b.wave).at(-1)!
    expect(last[3][0]).toBeCloseTo(b.cx, 2)
    expect(last[3][1]).toBeCloseTo(b.cy, 2)
    expect(b.arcs).toHaveLength(4)
  })
  it('C: rotations cover the full circle', () => {
    expect(guillocheDevice(320, 12).rotations).toEqual([0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330])
  })
  it('is deterministic', () => {
    expect(flutePath(0, 200, 50, 20, 64)).toBe(flutePath(0, 200, 50, 20, 64))
  })
})
