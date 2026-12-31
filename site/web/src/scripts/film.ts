// The flight over the valley and into the factory. Frames were rendered in Blender (site/3d/scripts/shoot_flight.py, and site/3d/roof/shoot_film.py for the part where the roof lifts off); the scroll only picks the moment.
// Each frame comes with where every place is in it, so the names and routes stay on their buildings. Between two frames the picture is slid,
// turned and scaled by the same amount those places moved, which keeps a slow scroll smooth with fewer frames to download.
import type { gsap as G } from 'gsap'

type P = [number, number]
type Data = { n: number; size: [number, number]; places: Record<string, (P | null)[]>; routes: Record<string, (P | null)[][]> }
type Move = [a: number, b: number, x: number, y: number]
const root = document.documentElement, $ = <T extends Element>(q: string) => document.querySelector<T>(q)!
/** How far the page has scrolled, in hundredths of a screen, on the left; the frame of the flight on the right. It slows down where there is something to read.
 *  The last stop is the whole length, so .take is that plus one screen (site.css). Frames 51 to 104 (26 to 70 on a phone) are the ones inside the factory. */
const PACE = [[0, 0], [36, 1], [120, 31.4], [192, 36.6], [252, 48.5], [300, 53], [430, 73.5], [606, 85], [690, 104], [710, 108], [764, 112.2], [842, 118], [914, 139.3], [968, 144]]
const TALL = [[0, 0], [30, .5], [100, 15.5], [160, 18.1], [210, 24.4], [250, 27], [375, 46.5], [528, 55], [598, 70], [618, 73], [670, 76.8], [735, 79.2], [795, 87.6], [840, 90]]
/** When each caption is up, in the same hundredths of a screen. in1 to in3 are the three labels inside the factory; in0 the roof lifts off, in4 it comes back. */
type Beats = Record<string, [number, number]>
const BEATS: Beats = { open: [-1, 54], buyer: [90, 216], make: [240, 340], in0: [340, 424], in1: [424, 486], in2: [486, 546], in3: [546, 618], in4: [618, 688], bank: [718, 862], ways: [890, 1e4] }
const TALL_BEATS: Beats = { open: [-1, 45], buyer: [75, 180], make: [200, 290], in0: [290, 368], in1: [368, 420], in2: [420, 472], in3: [472, 536], in4: [536, 596], bank: [630, 750], ways: [775, 1e4] }
const mix = (a: number, b: number, f: number) => a + (b - a) * f
const pace = (p: number, on: number[][]) => { const i = Math.max(1, on.findIndex((k) => k[0] >= p)), [a, b] = [on[i - 1], on[i]], f = Math.max(0, Math.min(1, (p - a[0]) / (b[0] - a[0]))); return mix(a[1], b[1], f) }

/** The slide, turn and scale that best carries one set of points to another. */
function fit(from: P[], to: P[]): Move {
  const n = from.length; if (n < 3) return [1, 0, 0, 0]
  const mean = (q: P[]) => q.reduce((s, v) => [s[0] + v[0] / n, s[1] + v[1] / n] as P, [0, 0]), [ax, ay] = mean(from), [bx, by] = mean(to)
  let c = 0, s = 0, d = 0; from.forEach((v, i) => { const x = v[0] - ax, y = v[1] - ay, u = to[i][0] - bx, w = to[i][1] - by; c += x * u + y * w; s += x * w - y * u; d += x * x + y * y })
  const a = c / d, b = s / d; return [a, b, bx - a * ax + b * ay, by - b * ax - a * ay]
}
const part = ([a, b, x, y]: Move, f: number): Move => [mix(1, a, f), b * f, x * f, y * f]
const back = ([a, b, x, y]: Move): Move => { const d = a * a + b * b; return [a / d, -b / d, -(a * x + b * y) / d, (b * x - a * y) / d] }
const then = (m: Move, n: Move): Move => [n[0] * m[0] - n[1] * m[1], n[1] * m[0] + n[0] * m[1], n[0] * m[2] - n[1] * m[3] + n[2], n[1] * m[2] + n[0] * m[3] + n[3]] // m first, then n

export async function film(gsap: typeof G, phone: boolean) {
  const T = (await (await fetch(`/film/${phone ? 'tall' : 'wide'}.json`)).json()) as Data, N = T.n, [PW, PH] = T.size, dir = `/film/${phone ? 'tall' : 'wide'}`
  const STOPS = phone ? TALL : PACE, WHEN = phone ? TALL_BEATS : BEATS, END = STOPS[STOPS.length - 1][0]
  if (N - 1 !== STOPS[STOPS.length - 1][1]) throw new Error('The flight is not fully rendered yet') // the still picture stays until every frame is there
  const take = $<HTMLElement>('#take'), hero = $<HTMLElement>('#hero'), reel = $<HTMLCanvasElement>('#reel'), ink = reel.getContext('2d', { alpha: false })!, how = $<HTMLElement>('#how')
  const pins = [...document.querySelectorAll<HTMLElement>('[data-pin]')], lines = [...document.querySelectorAll<SVGGElement>('[data-route]')], beats = [...document.querySelectorAll<HTMLElement>('[data-beat]')]
  const note = $<HTMLElement>('#hero>.fine')
  const run = () => take.offsetHeight - hero.offsetHeight, state = { p: 0, rest: 1 } // rest: 0 while moving, 1 when stopped on one whole frame

  const near = Object.values(T.routes).map((r) => r.map((f) => f.filter((_, i) => i % 3 === 0))), moves: Move[] = Array.from({ length: N - 1 }, (_, i) => {
    const from: P[] = [], to: P[] = [], hall = T.routes.hall, inside = !!hall?.[i][0] && !!hall[i + 1][0] // near the factory the picture follows its floor, not the far hills
    for (const r of inside ? [hall] : [...Object.values(T.places).map((q) => q.map((v) => [v])), ...near]) r[i].forEach((v, k) => { const w = r[i + 1][k]; if (v && w && Math.max(...v.map((z) => Math.abs(z - .5))) < .7) { from.push([v[0] * PW, v[1] * PH]); to.push([w[0] * PW, w[1] * PH]) } })
    return fit(from, to)
  })

  // ---- frames: every 8th first, then the gaps. Only a few stay decoded.
  const files: (Blob | null)[] = Array(N).fill(null), open = new Map<number, ImageBitmap>(), busy = new Set<number>(), KEEP = phone ? 14 : 22
  const order = [...new Set([0, N - 1, ...[8, 4, 2, 1].flatMap((s) => Array.from({ length: Math.ceil(N / s) }, (_, i) => i * s))])], now = () => { const n = pace(state.p * END, STOPS); return mix(n, Math.round(n), state.rest) }
  const load = async () => {
    for (let i = order.shift(); i !== undefined; i = order.shift()) {
      try { const r = await fetch(`${dir}/${String(i).padStart(3, '0')}.avif`); if (r.ok) { files[i] = await r.blob(); if (Math.abs(i - now()) < 9) void wake(i) } } catch { /* the nearest frame that did arrive is used instead */ }
    }
  }
  const wake = async (i: number) => {
    if (open.has(i) || busy.has(i) || !files[i]) return
    busy.add(i)
    try {
      open.set(i, await createImageBitmap(files[i]!)); busy.delete(i)
      if (open.size > KEEP) { const n = now(), far = [...open.keys()].sort((a, c) => Math.abs(c - n) - Math.abs(a - n))[0]; open.get(far)!.close(); open.delete(far) }
      drawing ||= requestAnimationFrame(() => { drawing = 0; draw() }) // several pictures can be ready at once: one drawing is enough
    } catch { busy.delete(i); files[i] = null }
  }

  let W = 0, H = 0, k = 1, ox = 0, oy = 0
  const size = () => {
    W = hero.offsetWidth; H = hero.offsetHeight; k = Math.max(W / PW, H / PH) * 1.02; ox = (W - PW * k) / 2; oy = (H - PH * k) / 2
    const d = Math.min(devicePixelRatio, phone ? 2 : 1.5, (phone ? 900 : 1920) / W); reel.width = Math.round(W * d); reel.height = Math.round(H * d); $('#ways').setAttribute('viewBox', `0 0 ${W} ${H}`)
  }
  const spot = (q: P): P => [q[0] * PW * k + ox, q[1] * PH * k + oy]
  const put = (i: number, m: Move, alpha: number) => {
    const d = reel.width / W, s = k * d; ink.globalAlpha = alpha
    ink.setTransform(s * m[0], s * m[1], -s * m[1], s * m[0], s * m[2] + ox * d, s * m[3] + oy * d); ink.drawImage(open.get(i)!, 0, 0, PW, PH)
  }
  const within = (list: string | undefined) => !!beat && !!list?.split(' ').includes(beat)
  // Inside the factory the labels arrive one by one. A wide screen keeps them all; on a phone the earlier ones shrink to their name.
  const on = (e: HTMLElement) => within(e.dataset.on) || (!phone && within(e.dataset.stay))
  const shift = new Map<HTMLElement, number>(), boxes = new Map<HTMLElement, DOMRect>(), pinBox = pins.map((e) => e.querySelector<HTMLElement>('div')!)
  let shown = false, beat = '', drawing = 0
  function draw() {
    let n = now(); const i = Math.min(N - 2, Math.floor(n)), f = n - i
    ink.imageSmoothingQuality = 'medium'
    if (open.has(i)) {
      const m = moves[i]; if (f > .01) { ink.setTransform(1, 0, 0, 1, 0, 0); put(i, [1, 0, 0, 0], 1) } put(i, part(m, f), 1)
      const seen = Math.max(0, Math.min(1, (f - .5) * 3.2 + .5)); if (seen > .01 && open.has(i + 1)) put(i + 1, then(back(m), part(m, f)), seen) // a short change-over: near and far places move apart, and a long one shows both
    } else { const j = [...open.keys()].sort((a, b) => Math.abs(a - n) - Math.abs(b - n))[0]; if (j === undefined) return; put(j, [1, 0, 0, 0], 1); n = j }
    if (!shown) { shown = true; root.classList.add('rolling') }
    const a = Math.min(N - 2, Math.floor(n)), g = n - a, at = (q: (P | null)[]) => (q[a] && q[a + 1] ? spot([mix(q[a]![0], q[a + 1]![0], g), mix(q[a]![1], q[a + 1]![1], g)]) : null)

    const next = Object.keys(WHEN).find((b) => state.p * END >= WHEN[b][0] && state.p * END < WHEN[b][1]) ?? ''
    if (next !== beat) { beat = next; hero.dataset.now = beat; beats.forEach((e) => e.toggleAttribute('data-up', within(e.dataset.beat))); boxes.clear() }
    // Change every label first, then measure them all, then move them: measuring in between makes the browser lay the page out again for each one.
    pins.forEach((e) => e.toggleAttribute('data-full', on(e))); const sizes = pinBox.map((b) => [b.offsetWidth, b.offsetHeight])
    const words = beats.filter((e) => within(e.dataset.beat) && !e.classList.contains('told')).flatMap((e) => [...e.children].filter((c) => (c as HTMLElement).offsetWidth).map((c) => { const el = c as HTMLElement; if (!boxes.has(el)) { const t = document.createRange(); t.selectNodeContents(el); boxes.set(el, t.getBoundingClientRect()) }; return boxes.get(el)! })), top = hero.getBoundingClientRect().top
    const taken: number[][] = [...words, note.getBoundingClientRect()].map((r) => [r.left - 14, r.top - top - 14, r.right + 14, r.bottom - top + 14])
    for (const [e, box, [w, h]] of pins.map((e, z) => [e, pinBox[z], sizes[z]] as const).sort((x, y) => +on(y[0]) - +on(x[0]))) {
      const q = at(T.places[e.dataset.pin!]); if (!q) { e.style.opacity = '0'; continue }
      const away = w / 2 - 16, last = shift.get(e) ?? 0
      // The label stands over its place, or beside it when words or another label are already there. It stays on the side it chose.
      const clear = (by: number) => { const x = Math.max(10 + w / 2, Math.min(W - 10 - w / 2, q[0] + by)), r = [x - w / 2, q[1] - h - 34, x + w / 2, q[1] + 12]; return Math.abs(x - q[0]) <= away + 1 && q[0] > 24 && q[0] < W - 24 && r[1] > (phone ? 76 : 84) && q[1] < H - 40 && !taken.some((t) => r[0] < t[2] && r[2] > t[0] && r[1] < t[3] && r[3] > t[1]) ? { x, r } : null }
      const hide = e.dataset.stay !== undefined ? !on(e) && !within(e.dataset.stay) : beat.startsWith('in') || beat === 'ways' && !on(e) || e.dataset.on === 'ways' && beat !== 'ways'
      const at_ = hide ? null : [last, 0, away, -away].map((by) => ({ by, got: clear(by) })).find((v) => v.got), ok = !!at_, x = at_?.got?.x ?? q[0]
      if (at_?.got) { taken.push(at_.got.r); shift.set(e, at_.by) }
      e.style.opacity = ok ? '1' : '0'; e.style.transform = `translate(${q[0].toFixed(1)}px,${q[1].toFixed(1)}px)`; box.style.setProperty('--dx', `${(x - q[0]).toFixed(1)}px`)
    }
    for (const e of lines) {
      const r = T.routes[e.dataset.route!]; let path = '', pen = false
      r[a].forEach((v, z) => {
        const w = r[a + 1][z], p = v && w ? spot([mix(v[0], w[0], g), mix(v[1], w[1], g)]) : null, far = !p || Math.abs(p[0] - W / 2) > W * 2 || Math.abs(p[1] - H / 2) > H * 2
        if (far) { pen = false; return } path += `${pen ? 'L' : 'M'}${p![0].toFixed(1)} ${p![1].toFixed(1)}`; pen = true
      }); for (const l of e.children) l.setAttribute('d', path)
    }
  }
  const tick = () => {
    const n = Math.round(now()); [0, 1, -1, 2, 3, -2, 4, 5, 6, -3, 8].forEach((d) => { if (n + d >= 0 && n + d < N) void wake(n + d) })
    if (!open.size) for (let d = 0; d < N; d++) { const i = [n - d, n + d].find((q) => files[q]); if (i !== undefined) { void wake(i); break } }
    draw()
  }

  root.classList.add('flying'); hero.dataset.now = 'open'; size() // the class sets the height, so measure after it
  const still = gsap.to(state, { rest: 1, duration: .5, delay: .12, ease: 'power2.out', paused: true, onUpdate: tick }), moving = () => { state.rest = Math.max(0, state.rest - .2); tick(); still.invalidate().restart(true) }
  const tw = gsap.to(state, { p: 1, ease: 'none', onUpdate: moving, scrollTrigger: { trigger: take, start: 'top top', end: () => `+=${run()}`, scrub: .5, invalidateOnRefresh: true } })
  const go = (y: number) => { scrollTo({ top: y, behavior: 'instant' }); tw.scrollTrigger?.getTween()?.progress(1); tick() } // someone using the keyboard goes straight to the picture that holds the button they are on
  hero.addEventListener('focusin', (e) => { if (scrollY > 4 && scrollY < run() && (e.target as Element).matches(':focus-visible')) go(0) })
  how.addEventListener('focusin', () => { if (scrollY < run() - 2) go(run()) })
  addEventListener('resize', () => { boxes.clear(); size(); draw() }); void document.fonts.ready.then(() => { boxes.clear(); draw() })
  void Promise.all(Array.from({ length: 6 }, load)); tick()
}
