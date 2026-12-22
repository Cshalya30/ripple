// All scroll motion. Nothing here runs when the visitor asks for less motion, and the page is whole without it.
import { PHONE } from '../lib/useMedia.ts'
const root = document.documentElement

async function start() {
  const [{ gsap }, { ScrollTrigger }] = await Promise.all([import('gsap'), import('gsap/ScrollTrigger')])
  gsap.registerPlugin(ScrollTrigger); ScrollTrigger.config({ ignoreMobileResize: true })
  const phone = matchMedia(PHONE).matches
  if (root.classList.contains('film')) (await import('./film.ts')).film(gsap, phone)

  // One grammar between sections: the dark edge is brushed across, then the heading is painted on. Whatever is already on screen is left alone.
  const below = (e: Element) => e.getBoundingClientRect().top > innerHeight * .92
  document.querySelectorAll<HTMLElement>('.edge').forEach((e) => { if (below(e)) gsap.fromTo(e, { scaleX: 0 }, { scaleX: 1, ease: 'none', scrollTrigger: { trigger: e, start: 'top 98%', end: 'top 55%', scrub: .3 } }) })
  document.querySelectorAll<HTMLElement>('[data-brush]').forEach((e) => {
    const film = root.classList.contains('flying') && !!e.closest('#how')
    if (!film && !below(e)) return
    const dry = { clipPath: 'inset(-12% 100% -14% -2%)' }, wet = { clipPath: 'inset(-12% -2% -14% -2%)' }
    gsap.set(e, dry); const paint = () => gsap.to(e, { ...wet, duration: .75, ease: 'power2.inOut', clearProps: 'clipPath', overwrite: true })
    if (film) { addEventListener('ripple:landed', paint, { once: true }); if (root.classList.contains('landed')) paint() }
    else ScrollTrigger.create({ trigger: e, start: 'top 82%', once: true, onEnter: paint })
  })
  // The stamp lands once.
  document.querySelectorAll<HTMLElement>('[data-stamp]').forEach((e) => {
    if (!below(e)) return
    gsap.set(e, { opacity: 0 }); ScrollTrigger.create({ trigger: e, start: 'top 80%', once: true, onEnter: () => gsap.fromTo(e, { opacity: 0, scale: 1.35 }, { opacity: 1, scale: 1, duration: .22, ease: 'power3.in', clearProps: 'opacity,scale' }) })
  })
  // The marigold line keeps its tip about two thirds down the screen, so it also shows how far you are.
  document.querySelectorAll<SVGSVGElement>('.thread').forEach((s) => {
    if (getComputedStyle(s).display === 'none') return
    const path = s.querySelector('path')!, len = path.getTotalLength(), N = 60, ys: number[] = [0]
    let top = 0; for (let i = 1; i <= N; i++) { top = Math.max(top, path.getPointAtLength((len * i) / N).y); ys.push(top) }
    const box = s.viewBox.baseVal.height
    // The line follows the page down; sideways runs are spread over a little scroll so they are seen being drawn.
    const goal = ys.map((y, i) => (y / box) * .82 + (i / N) * .18)
    gsap.set(path, { strokeDasharray: 1, strokeDashoffset: 1 })
    ScrollTrigger.create({ trigger: s, start: 'top 68%', end: 'bottom 68%', scrub: true, onUpdate: (t) => { let i = goal.findIndex((g) => g > t.progress); if (i < 0) i = N; const a = goal[i - 1] ?? 0, k = i ? i - 1 + (goal[i] > a ? (t.progress - a) / (goal[i] - a) : 1) : 0; path.style.strokeDashoffset = String(t.progress >= 1 ? 0 : 1 - Math.min(1, k / N)) } })
  })
  document.querySelectorAll<HTMLElement>('[data-fill]').forEach((e) => { if (below(e)) gsap.fromTo(e, { scaleX: 0 }, { scaleX: 1, duration: .9, ease: 'power2.out', clearProps: 'scale', scrollTrigger: { trigger: e, start: 'top 66%', once: true } }) })
  document.fonts.ready.then(() => ScrollTrigger.refresh())
}

if (root.classList.contains('move')) {
  const soon = () => ('requestIdleCallback' in window ? requestIdleCallback(() => void start(), { timeout: 1200 }) : setTimeout(start, 200))
  document.readyState === 'complete' ? soon() : addEventListener('load', soon, { once: true })
}
