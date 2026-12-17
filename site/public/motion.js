// The only client JS on the site (well under 1 KB). A static file, not an inline script, so the site's CSP can stay
// script-src 'self'. It plays the hero device once, plays the ripple chain once when it scrolls into view, and
// switches the header to its light, sticky state after the hero. Nothing animates under reduced motion, Save-Data or
// low device memory; the static state is the complete design, and everything is visible without JS.
;(() => {
  const nav = navigator
  const motion = !matchMedia('(prefers-reduced-motion: reduce)').matches && !(nav.connection && nav.connection.saveData) && (nav.deviceMemory ?? 4) >= 4
  const io = 'IntersectionObserver' in window

  if (motion) {
    for (const svg of document.querySelectorAll('.hero [data-device]')) {
      for (const p of svg.querySelectorAll('.draw')) if (p.getTotalLength) p.style.setProperty('--len', String(Math.ceil(p.getTotalLength())))
      svg.classList.add('is-playing')
    }
  }

  const chain = document.querySelector('[data-chain]')
  if (chain && motion && io) {
    chain.classList.add('will-play')
    const watch = new IntersectionObserver((entries) => {
      if (entries.some((e) => e.isIntersecting)) { chain.classList.add('is-playing'); watch.disconnect() }
    }, { threshold: 0.35 })
    watch.observe(chain)
  }

  const header = document.querySelector('[data-header]')
  const hero = document.querySelector('[data-hero]')
  if (header && hero && io) {
    new IntersectionObserver(([e]) => header.classList.toggle('is-stuck', !e.isIntersecting), { rootMargin: '-64px 0px 0px 0px' }).observe(hero)
  }
})()
