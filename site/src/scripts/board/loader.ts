// Decides between the designed still (the default in the HTML) and the live 3D board, then loads the scene as its own
// file only after the page has loaded and gone idle. The headline and button never wait for any of this.
// Still, not live: reduced motion, Save-Data, low device memory (<4 GB), few cores, no WebGL2, or ?still in the URL.
const root = document.querySelector<HTMLElement>('[data-board]')

function webgl2(): boolean {
  try {
    const gl = document.createElement('canvas').getContext('webgl2')
    gl?.getExtension('WEBGL_lose_context')?.loseContext()
    return !!gl
  } catch {
    return false
  }
}

function canGoLive(): boolean {
  const nav = navigator as Navigator & { deviceMemory?: number; connection?: { saveData?: boolean } }
  if (new URLSearchParams(location.search).has('still')) return false
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return false
  if (nav.connection?.saveData) return false
  if ((nav.deviceMemory ?? 8) < 4 || (nav.hardwareConcurrency ?? 8) < 4) return false
  return webgl2()
}

async function start(el: HTMLElement) {
  const { mount } = await import('./scene')
  const board = mount(el)
  await board.ready
  // Only pin the hero if the visitor is still near the top; otherwise switching layouts would move what they read.
  if (scrollY > innerHeight * 0.2) { board.dispose(); return }
  el.classList.add('board-live', 'board-ready')
}

if (root && canGoLive()) {
  const go = () => {
    const idle = (window as Window & { requestIdleCallback?: (cb: () => void, o?: { timeout: number }) => number }).requestIdleCallback
    const run = () => { start(root).catch(() => root.classList.remove('board-live', 'board-ready')) }
    if (idle) idle(run, { timeout: 1500 }); else setTimeout(run, 200)
  }
  if (document.readyState === 'complete') go(); else addEventListener('load', go, { once: true })
}
