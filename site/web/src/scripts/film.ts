// The walk along the wall. Frames were rendered in Blender (site/3d/scripts/scene_take.py); scroll only picks the moment.
// The camera faces the wall square on, so any frame can be slid and scaled to a pose between two frames. That keeps it smooth, and lets it run before every frame has arrived.
import type { gsap as G } from 'gsap'
import wide from '../data/take_wide.json'
import tall from '../data/take_phone.json'

type Pose = number[] // centre x, width, centre z, in metres on the wall
const root = document.documentElement, $ = <T extends Element>(q: string) => document.querySelector<T>(q)!

export function film(gsap: typeof G, phone: boolean) {
  const T = phone ? tall : wide, N = T.n, [PW, PH] = T.size, poses = T.frames as Pose[], first = poses[0]
  const take = $<HTMLElement>('#take'), hero = $<HTMLElement>('#hero'), reel = $<HTMLCanvasElement>('#reel'), how = $<HTMLElement>('#how'), ink = reel.getContext('2d', { alpha: false })!
  const stills = [...document.querySelectorAll<HTMLElement>('[data-still]')], wall = $<SVGGElement>(`.wallwords.${phone ? 'ph' : 'dt'} [data-wall]`), says = [...wall.querySelectorAll<SVGGElement>('[data-from]')]
  const rects = says.map((s) => s.querySelector('rect')!), widths = rects.map((r) => +r.getAttribute('width')!), nav = $<HTMLElement>('.hero nav')
  // The painted words are laid out once, at the closest the camera gets, then moved as one picture. Laying them out on every frame cost a slow phone half its speed.
  const words = wall.ownerSVGElement!, near0 = poses.reduce((a, b) => (b[1] < a[1] ? b : a)), big = PW / near0[1], set = [PW / 2 - near0[0] * big, PH / 2 + near0[2] * big], last: number[] = []
  wall.setAttribute('transform', `matrix(${big / 100} 0 0 ${big / 100} ${set[0]} ${set[1]})`)
  const run = () => take.offsetHeight - hero.offsetHeight
  const state = { p: 0 }; let alive = true

  // ---- frames: every 8th first, then the gaps. Only a few stay decoded.
  const files: (Blob | null)[] = Array(N).fill(null), open = new Map<number, ImageBitmap>(), busy = new Set<number>(), KEEP = 26
  const order = [...new Set([0, N - 1, ...[8, 4, 2, 1].flatMap((s) => Array.from({ length: Math.ceil(N / s) }, (_, i) => i * s))])].filter((i) => !phone || i % 2 === 0) // a phone gets every second frame: half the data, and just as smooth, because each is slid between places
  const load = async () => {
    for (let i = order.shift(); i !== undefined && alive; i = order.shift()) {
      try { const r = await fetch(`/film/${phone ? 'p' : 'a'}/${String(i).padStart(3, '0')}.avif`); if (r.ok) { files[i] = await r.blob(); if (Math.abs(i - state.p * (N - 1)) < 9) wake(i) } } catch { /* the nearest frame that did arrive is used instead */ }
    }
  }
  const wake = async (i: number) => {
    if (open.has(i) || busy.has(i) || !files[i]) return
    busy.add(i)
    try {
      const b = await createImageBitmap(files[i]!); busy.delete(i); open.set(i, b)
      if (open.size > KEEP) { const now = state.p * (N - 1), far = [...open.keys()].sort((a, c) => Math.abs(c - now) - Math.abs(a - now))[0]; open.get(far)!.close(); open.delete(far) }
      draw()
    } catch { busy.delete(i); files[i] = null }
  }
  const size = () => { const k = Math.min(devicePixelRatio, phone ? 2 : 1.25), w = Math.min(Math.round(hero.offsetWidth * k), phone ? 600 : 1280); if (reel.width !== w) { reel.width = w; reel.height = Math.round((w * PH) / PW) } }

  const at = (n: number): Pose => { const i = Math.min(N - 2, Math.floor(n)), f = n - i; return poses[i].map((v, k) => v + (poses[i + 1][k] - v) * f) }
  let shown = false, away = false
  function draw() {
    const n = state.p * (N - 1), now = at(n), [x, w, z] = now, k = reel.width / w
    const have = [...open.keys()].filter((i) => files[i]).sort((a, b) => Math.abs(a - n) - Math.abs(b - n)), near = have[0]
    const on = state.p > .002 && ((near !== undefined && Math.abs(near - n) < 12) || state.p > .06)
    if (on !== shown) { shown = on; root.classList.toggle('rolling', on) }
    if (on) {
      ink.imageSmoothingQuality = phone ? 'low' : 'medium'
      if (near === undefined || Math.abs(near - n) > 2) { // frames still on their way: bare wall, green paint and its edge, so nothing is ever blank
        const y = (z + (w * PH) / PW / 2 - T.line) * k; ink.globalAlpha = 1
        ink.fillStyle = '#D2C7B2'; ink.fillRect(0, 0, reel.width, reel.height); ink.fillStyle = '#1B5B43'; ink.fillRect(0, y, reel.width, reel.height); ink.fillStyle = '#0B2E22'; ink.fillRect(0, y, reel.width, .035 * k)
      }
      const other = have.find((i) => (i - n) * (near - n) < 0), put = (i: number) => {
        const [fx, fw, fz] = poses[i], s = fw / w, fh = (fw * PH) / PW, h = (w * PH) / PW
        ink.drawImage(open.get(i)!, (fx - fw / 2 - x + w / 2) * k, (z + h / 2 - fz - fh / 2) * k, reel.width * s, reel.height * s)
      }
      if (near === undefined) { /* the bare wall is enough */ } else if (near !== n) { ink.globalAlpha = 1; if (other !== undefined) put(other); put(near) } else put(near)
    }
    const r = first[1] / w, u = hero.offsetWidth / PW, tx = (PW / 2) * (1 - r) + ((first[0] - x) * PW) / w, ty = (PH / 2) * (1 - r) - ((first[2] - z) * PW) / w
    const W = u * PW, move = state.p ? `translate(${(tx * u).toFixed(2)}px,${(ty * u).toFixed(2)}px) scale(${r.toFixed(5)})` : ''
    const gone = tx * u < -W * r; if (!gone || !away) for (const e of stills) { e.style.transform = move; e.style.visibility = gone ? 'hidden' : '' }
    away = gone
    const s = PW / w, q = s / big; words.style.transform = `translate(${((PW / 2 - x * s - set[0] * q) * u).toFixed(2)}px,${((PH / 2 + z * s - set[1] * q) * u).toFixed(2)}px) scale(${q.toFixed(5)})`
    says.forEach((g, i) => {
      const a = +g.dataset.from!, b = +g.dataset.to!, seen = Math.max(0, Math.min(1, (state.p - a) / .12))
      if (last[i] !== seen) { last[i] = seen; rects[i].setAttribute('width', String(widths[i] * seen)) } g.style.opacity = String(Math.max(0, Math.min(1, (b + .06 - state.p) / .06)))
    })
    wall.style.opacity = String(Math.min(1, state.p / .06) * Math.max(0, Math.min(1, (.97 - state.p) / .07)))
    nav.style.opacity = String(Math.max(0, 1 - state.p / .08)); nav.style.pointerEvents = state.p > .08 ? 'none' : ''
    const landed = state.p > .996
    if (landed !== root.classList.contains('landed')) { root.classList.toggle('landed', landed); if (landed) dispatchEvent(new Event('ripple:landed')) }
  }
  const tick = () => {
    if (state.p > .002) dispatchEvent(new Event('ripple:film'))
    const n = Math.round(state.p * (N - 1)), ahead = [0, 1, -1, 2, 3, -2, 4, 5, 6, -3, 8, 10]
    ahead.forEach((d) => { if (n + d >= 0 && n + d < N) void wake(n + d) })
    if (!open.size) for (let d = 0; d < N; d++) { const i = [n - d, n + d].find((q) => files[q]); if (i !== undefined) { void wake(i); break } }
    draw()
  }

  size(); root.classList.add('flying')
  const tw = gsap.to(state, { p: 1, ease: 'none', onUpdate: tick, scrollTrigger: { trigger: take, start: 'top top', end: () => `+=${run()}`, scrub: .35, invalidateOnRefresh: true } })
  // Someone using the keyboard goes straight to the picture that holds the button they are on.
  const go = (y: number) => { scrollTo({ top: y, behavior: 'instant' }); tw.scrollTrigger?.getTween()?.progress(1); tick() }
  hero.addEventListener('focusin', (e) => { if (scrollY > 4 && scrollY < run() && (e.target as Element).matches(':focus-visible')) go(0) })
  how.addEventListener('focusin', () => { if (scrollY < run() - 2) go(run()) })
  addEventListener('resize', () => { size(); draw() })
  void Promise.all(Array.from({ length: 6 }, load)); tick()
  return () => { alive = false }
}
