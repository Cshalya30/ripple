// The flight, and lines that draw themselves once when they come into view. Nothing here runs when the visitor asks for less motion, and the page is whole without it.
import { PHONE } from '../lib/useMedia.ts'
const root = document.documentElement

const bar = document.querySelector('.bar')!
const over = () => bar.toggleAttribute('data-over', scrollY > (document.querySelector<HTMLElement>(root.classList.contains('flying') ? '#take' : '#hero .still')?.offsetHeight ?? 300) - 80) // without the flight, the words start right under the picture
addEventListener('scroll', over, { passive: true }); over()

async function start() {
  if (root.classList.contains('film')) {
    const [{ gsap }, { ScrollTrigger }] = await Promise.all([import('gsap'), import('gsap/ScrollTrigger')])
    gsap.registerPlugin(ScrollTrigger); ScrollTrigger.config({ ignoreMobileResize: true })
    try { await (await import('./film.ts')).film(gsap, matchMedia(PHONE).matches) } catch { root.classList.remove('film', 'flying') } // the still picture and the same words are already on the page
    document.fonts.ready.then(() => ScrollTrigger.refresh())
  }
  const seen = new IntersectionObserver((all) => all.forEach((e) => { if (e.isIntersecting) { e.target.removeAttribute('data-draw'); seen.unobserve(e.target) } }), { rootMargin: '0px 0px -18% 0px' })
  document.querySelectorAll('[data-draw]').forEach((e) => (e.getBoundingClientRect().top > innerHeight ? seen.observe(e) : e.removeAttribute('data-draw')))
}
if (root.classList.contains('move')) {
  const soon = () => ('requestIdleCallback' in window ? requestIdleCallback(() => void start(), { timeout: 1200 }) : setTimeout(start, 200))
  document.readyState === 'complete' ? soon() : addEventListener('load', soon, { once: true })
} else document.querySelectorAll('[data-draw]').forEach((e) => e.removeAttribute('data-draw'))
