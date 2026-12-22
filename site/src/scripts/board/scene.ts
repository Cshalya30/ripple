// The home-page board scene (direction A, Kraft Board). Loaded by loader.ts only after the page is interactive, as its
// own file, and only where it can run well. Everything is modelled here in code: a regular slotted carton (RSC) built
// as a hinged blank of single-wall board, a procedural kraft-fibre texture, real flute cross-sections on the cut
// edges, and a ripple + film-grain shader. No images, no models, no network.
//
// Scroll story (p = 0..1 through the pinned hero):
//   0.06–0.36  the closed carton unfolds into a flat sheet (flaps first, then the sides unroll)
//   0.40–0.92  four panels light up in turn; each sends a ripple through the board to the next; only the last is red
import {
  ACESFilmicToneMapping, Box3, BoxGeometry, CanvasTexture, Color, DirectionalLight, Group, HemisphereLight, Mesh,
  MeshStandardMaterial, PCFShadowMap, PerspectiveCamera, PlaneGeometry, Raycaster, RepeatWrapping, Scene,
  ShadowMaterial, SRGBColorSpace, Vector2, Vector3, WebGLRenderer,
} from 'three'

// Carton in world units: a 3:2:2.25 RSC. The board is a little thicker than life so the flutes read on screen.
const L = 1.2, W = 0.8, H = 0.9, F = W / 2, T = 0.034, G = 0.13
const PITCH = T * 2.2          // flute pitch along a cut edge
const TEX = 0.85               // world units per kraft texture tile
const TW = 2 * L + 2 * W + G   // flat blank width
const STEP0 = 0.4, SEG = 0.13  // where the four panel steps start, and how long each one lasts (in p)
const WIDTHS = [L, W, L, W]

const clamp01 = (x: number) => Math.min(1, Math.max(0, x))
const smooth = (a: number, b: number, x: number) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t) }
const lerp = (a: number, b: number, t: number) => a + (b - a) * t

function rng(seed: number) {
  let s = seed >>> 0
  return () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296)
}

/** Seamless kraft liner: pulp mottling, fibres along the machine direction, and dark specks from recycled pulp. */
function kraftCanvas(base: string, seed: number, size = 512): HTMLCanvasElement {
  const c = document.createElement('canvas')
  c.width = c.height = size
  const g = c.getContext('2d')!
  const r = rng(seed)
  g.fillStyle = base
  g.fillRect(0, 0, size, size)
  // draw a mark, and its copies across the tile edges, so the texture repeats without seams
  const tile = (x: number, y: number, pad: number, draw: (x: number, y: number) => void) => {
    for (const dx of [-size, 0, size]) for (const dy of [-size, 0, size]) {
      const X = x + dx, Y = y + dy
      if (X > -pad && X < size + pad && Y > -pad && Y < size + pad) draw(X, Y)
    }
  }
  for (let i = 0; i < 36; i++) {
    const x = r() * size, y = r() * size, rad = 40 + r() * 110, a = 0.025 + r() * 0.05, light = r() > 0.5
    tile(x, y, rad, (X, Y) => {
      const gr = g.createRadialGradient(X, Y, 0, X, Y, rad)
      gr.addColorStop(0, light ? `rgba(255,232,196,${a})` : `rgba(58,34,16,${a})`)
      gr.addColorStop(1, 'rgba(0,0,0,0)')
      g.fillStyle = gr
      g.fillRect(X - rad, Y - rad, rad * 2, rad * 2)
    })
  }
  g.lineCap = 'round'
  for (let i = 0; i < 5200; i++) {
    const x = r() * size, y = r() * size, len = 3 + r() * 13, ang = (r() - 0.5) * 0.7, a = 0.05 + r() * 0.16
    const dx = Math.cos(ang) * len, dy = Math.sin(ang) * len
    g.strokeStyle = r() > 0.45 ? `rgba(246,214,170,${a})` : `rgba(74,44,20,${a})`
    g.lineWidth = 0.5 + r() * 1.1
    tile(x, y, len, (X, Y) => { g.beginPath(); g.moveTo(X, Y); g.lineTo(X + dx, Y + dy); g.stroke() })
  }
  for (let i = 0; i < 260; i++) {
    const x = r() * size, y = r() * size, rad = 0.4 + r() * 1.1
    g.fillStyle = `rgba(36,22,10,${0.25 + r() * 0.35})`
    tile(x, y, 2, (X, Y) => { g.beginPath(); g.arc(X, Y, rad, 0, Math.PI * 2); g.fill() })
  }
  return c
}

/** One flute period of a cut edge: outer liner, the fluting medium as a sine, inner liner; air in shadow between. */
function fluteCanvas(): HTMLCanvasElement {
  const w = 256, h = 64, liner = Math.round(h * 0.16)
  const c = document.createElement('canvas')
  c.width = w
  c.height = h
  const g = c.getContext('2d')!
  g.fillStyle = '#3B2616'
  g.fillRect(0, 0, w, h)
  g.fillStyle = '#BC8954'
  g.fillRect(0, 0, w, liner)
  g.fillRect(0, h - liner, w, liner)
  g.strokeStyle = '#A9763F'
  g.lineWidth = h * 0.1
  const amp = h / 2 - liner - g.lineWidth / 2 + 1
  g.beginPath()
  for (let x = -2; x <= w + 2; x++) {
    const y = h / 2 + amp * Math.sin((x / w) * Math.PI * 2)
    if (x === -2) g.moveTo(x, y); else g.lineTo(x, y)
  }
  g.stroke()
  return c
}

/** A flat piece of board, w × h, centred on its origin. UVs are in world units, offset by where the piece sits in the
 *  flat blank (ox, oy), so the kraft grain runs continuously across the whole sheet like one real blank. */
function boardGeometry(w: number, h: number, ox: number, oy: number, segs: number) {
  const geo = new BoxGeometry(w, h, T, Math.max(2, Math.round(w * segs)), Math.max(2, Math.round(h * segs)), 1)
  const pos = geo.attributes.position, nor = geo.attributes.normal, uv = geo.attributes.uv
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i), v = (pos.getZ(i) + T / 2) / T
    if (Math.abs(nor.getX(i)) > 0.5) uv.setXY(i, y / PITCH, v)
    else if (Math.abs(nor.getY(i)) > 0.5) uv.setXY(i, x / PITCH, v)
    else uv.setXY(i, (x + ox) / TEX, (y + oy) / TEX)
  }
  return geo
}

type U<T> = { value: T }
interface Lit { uLit: U<number>; uRed: U<number>; uLitCol: U<Color>; uRedCol: U<Color> }

interface Hinge { g: Group; closed: number; axis: 'x' | 'y'; flap: boolean }

function buildBoard(anisotropy: number, segs: number) {
  const kraft = kraftCanvas('#A9743F', 7)
  const map = new CanvasTexture(kraft)
  map.colorSpace = SRGBColorSpace
  map.wrapS = map.wrapT = RepeatWrapping
  map.anisotropy = anisotropy
  const bump = new CanvasTexture(kraft)
  bump.wrapS = bump.wrapT = RepeatWrapping
  const fl = new CanvasTexture(fluteCanvas())
  fl.colorSpace = SRGBColorSpace
  fl.wrapS = RepeatWrapping
  fl.anisotropy = anisotropy

  // Shared by every board material: the travelling ripple and the grain clock.
  const shared = {
    uRipO: { value: new Vector3() }, uRipR: { value: 0 }, uRipA: { value: 0 }, uRipW: { value: 0.14 },
    uRipCol: { value: new Color('#FFB45E') }, uTime: { value: 0 },
  }
  const withRipple = (m: MeshStandardMaterial, lit?: Lit) => {
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, shared, lit ?? {})
      s.vertexShader = s.vertexShader
        .replace('#include <common>', '#include <common>\nuniform vec3 uRipO; uniform float uRipR; uniform float uRipA; uniform float uRipW; varying float vRip;')
        .replace('#include <begin_vertex>', `#include <begin_vertex>
          vec4 ripW = modelMatrix * vec4(transformed, 1.0);
          float ripD = distance(ripW.xyz, uRipO);
          vRip = uRipA * exp(-pow((ripD - uRipR) / uRipW, 2.0));
          transformed.z += vRip * 0.045;`)
      s.fragmentShader = s.fragmentShader
        .replace('#include <common>', `#include <common>\nuniform vec3 uRipCol; uniform float uTime; varying float vRip;${lit ? '\nuniform float uLit; uniform float uRed; uniform vec3 uLitCol; uniform vec3 uRedCol;' : ''}`)
        .replace('#include <map_fragment>', `#include <map_fragment>${lit ? '\ndiffuseColor.rgb = mix(diffuseColor.rgb, uRedCol, uRed * 0.92);' : ''}`)
        .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
          totalEmissiveRadiance += uRipCol * vRip * 0.55;${lit ? '\ntotalEmissiveRadiance += uLitCol * uLit * 0.34 + uRedCol * uRed * 0.06;' : ''}`)
        .replace('#include <dithering_fragment>', `#include <dithering_fragment>
          float grainN = fract(sin(dot(gl_FragCoord.xy + fract(uTime) * 61.0, vec2(12.9898, 78.233))) * 43758.5453);
          gl_FragColor.rgb += (grainN - 0.5) * 0.045;`)
    }
    m.customProgramCacheKey = () => (lit ? 'board-lit' : 'board')
    return m
  }
  const liner = (lit?: Lit) => withRipple(new MeshStandardMaterial({ map, bumpMap: bump, bumpScale: 1.4, roughness: 0.93, metalness: 0 }), lit)
  const edge = withRipple(new MeshStandardMaterial({ map: fl, roughness: 0.96, metalness: 0 }))
  const inner = withRipple(new MeshStandardMaterial({ map, color: '#D9C6AA', roughness: 0.96, metalness: 0 }))
  const flapOuter = liner()
  const lits: Lit[] = WIDTHS.map(() => ({
    uLit: { value: 0 }, uRed: { value: 0 }, uLitCol: { value: new Color('#F0973F') }, uRedCol: { value: new Color('#B3261E') },
  }))
  const outers = lits.map((l) => liner(l))
  const mats = (outer: MeshStandardMaterial) => [edge, edge, edge, edge, outer, inner]

  // The blank: four side panels in a row, hinged on their vertical creases, each with a top and bottom flap, and a
  // glue flap on the last panel. Closed angles fold it into the carton; zero is the flat sheet.
  const chain = new Group()
  const hinges: Hinge[] = []
  const panels: Mesh[] = []
  const meshes: Mesh[] = []
  let parent: Group = chain
  let x0 = 0
  WIDTHS.forEach((w, i) => {
    const hg = new Group()
    if (i > 0) {
      hg.position.x = WIDTHS[i - 1]
      hinges.push({ g: hg, closed: Math.PI / 2, axis: 'y', flap: false })
    }
    parent.add(hg)
    const panel = new Mesh(boardGeometry(w, H, x0 + w / 2, H / 2, segs), mats(outers[i]))
    panel.position.set(w / 2, H / 2, 0)
    panel.userData.step = i
    hg.add(panel)
    panels.push(panel)
    meshes.push(panel)
    for (const top of [true, false]) {
      const fg = new Group()
      fg.position.set(w / 2, top ? H : 0, 0)
      hg.add(fg)
      const flap = new Mesh(boardGeometry(w - 0.008, F, x0 + w / 2, top ? H + F / 2 : -F / 2, segs), mats(flapOuter))
      flap.position.y = top ? F / 2 : -F / 2
      flap.userData.step = i
      fg.add(flap)
      meshes.push(flap)
      // minor flaps (short panels) close first and sit just under the major flaps
      hinges.push({ g: fg, closed: (top ? -1 : 1) * (Math.PI / 2 + (i % 2 ? 0.06 : 0)), axis: 'x', flap: true })
    }
    x0 += w
    parent = hg
  })
  const gg = new Group()
  gg.position.x = W
  parent.add(gg)
  const glue = new Mesh(boardGeometry(G, H - 0.05, x0 + G / 2, H / 2, segs), mats(flapOuter))
  glue.position.set(G / 2, H / 2, -T)
  glue.userData.step = 3
  gg.add(glue)
  meshes.push(glue)
  hinges.push({ g: gg, closed: Math.PI / 2, axis: 'y', flap: false })
  for (const m of meshes) m.castShadow = true

  const tmp = new Vector3()
  return {
    chain, panels, meshes, lits, shared,
    /** u: 0 closed carton → 1 flat sheet. */
    setUnfold(u: number) {
      const flaps = 1 - smooth(0, 0.42, u), sides = 1 - smooth(0.3, 1, u)
      for (const h of hinges) h.g.rotation[h.axis] = h.closed * (h.flap ? flaps : sides)
      const k = smooth(0.3, 1, u)
      chain.position.set(-lerp(L / 2, TW / 2, k), -H / 2, lerp(W / 2, 0, k))
      glue.position.z = -T * sides   // tucked inside the front panel when closed, level with the sheet when flat
    },
    /** Centre of panel i's printed face, in world space (call after the scene's matrices are updated). */
    centre(i: number, out: Vector3) { return panels[i].localToWorld(out.set(0, 0, T / 2)) },
    tmp,
  }
}

type Board = ReturnType<typeof buildBoard>

function makeRenderer(canvas: HTMLCanvasElement, antialias: boolean) {
  const r = new WebGLRenderer({ canvas, antialias, alpha: true, powerPreference: 'high-performance' })
  r.setClearColor(0x000000, 0)
  r.toneMapping = ACESFilmicToneMapping
  r.toneMappingExposure = 0.98
  r.shadowMap.enabled = true
  r.shadowMap.type = PCFShadowMap
  return r
}

/** Soft studio light: a warm sky/ground fill, a key that casts the contact shadow, a rim for the cut edges. */
function makeScene(board: Board, shadow: number) {
  const scene = new Scene()
  scene.add(new HemisphereLight('#FFF3E2', '#46301F', 1.15))
  const key = new DirectionalLight('#FFF0DA', 2.7)
  key.position.set(-2.6, 4.2, 3.6)
  key.castShadow = true
  key.shadow.mapSize.set(shadow, shadow)
  const sc = key.shadow.camera
  sc.left = sc.bottom = -3
  sc.right = sc.top = 3
  sc.near = 0.5
  sc.far = 14
  key.shadow.bias = -0.0004
  key.shadow.normalBias = 0.02
  key.shadow.radius = 5   // soft studio shadow
  scene.add(key)
  const rim = new DirectionalLight('#FFC98F', 1.5)
  rim.position.set(3.2, 1.6, -3.4)
  scene.add(rim)
  const fill = new DirectionalLight('#FFE6C7', 0.55)
  fill.position.set(2.5, 0.2, 4)
  scene.add(fill)
  const pivot = new Group()
  pivot.add(board.chain)
  scene.add(pivot)
  const catcherMat = new ShadowMaterial({ opacity: 0.32 })
  const catcher = new Mesh(new PlaneGeometry(5, 5), catcherMat)
  catcher.rotation.x = -Math.PI / 2
  catcher.position.y = -H / 2 - 0.002
  catcher.receiveShadow = true
  pivot.add(catcher)
  return { scene, pivot, catcher, catcherMat }
}

/** Lights for a given point in the panel story: s = 0..4 (step coordinate). Returns which panels are lit. */
function story(board: Board, s: number, centres: Vector3[]) {
  board.lits.forEach((l, i) => {
    const on = clamp01((s - i) * 5)
    l.uLit.value = i === 3 ? on * 0.3 : on
    l.uRed.value = i === 3 ? on : 0
  })
  const rip = board.shared
  if (s >= 0 && s < 4) {
    const a = Math.floor(s), f = s - a
    rip.uRipO.value.copy(centres[a])
    if (a < 3) {
      rip.uRipR.value = f * centres[a].distanceTo(centres[a + 1])
      rip.uRipA.value = Math.min(1, f * 6) * (1 - smooth(0.82, 1, f))
    } else {
      rip.uRipR.value = f * 1.8
      rip.uRipA.value = Math.min(1, f * 6) * (1 - f)
    }
  } else rip.uRipA.value = 0
}

export interface BoardHandle { ready: Promise<void>; dispose(): void }

/** The live scene inside the pinned hero. `root` is the tall scroll wrapper ([data-board]). */
export function mount(root: HTMLElement): BoardHandle {
  const hero = root.querySelector<HTMLElement>('[data-hero]')!
  const art = root.querySelector<HTMLElement>('[data-board-art]')!
  const copy = root.querySelector<HTMLElement>('.hero-copy')
  const list = root.querySelector<HTMLElement>('[data-board-steps]')!
  const items = [...list.querySelectorAll<HTMLElement>('li')]
  const say = root.querySelector<HTMLElement>('[data-board-say]')
  const hint = root.querySelector<HTMLElement>('[data-board-hint]')
  const tap = root.querySelector<HTMLElement>('[data-board-tap]')

  const canvas = document.createElement('canvas')
  canvas.className = 'board-canvas'
  canvas.setAttribute('aria-hidden', 'true')
  hero.prepend(canvas)

  const coarse = matchMedia('(pointer: coarse)').matches
  const small = matchMedia('(max-width: 760px)').matches
  const dprCap = coarse || small ? 1.5 : 2
  let quality = 1
  const renderer = makeRenderer(canvas, (devicePixelRatio || 1) < 1.5)
  const board = buildBoard(Math.min(8, renderer.capabilities.getMaxAnisotropy()), coarse ? 14 : 22)
  const { scene, pivot, catcher, catcherMat } = makeScene(board, coarse ? 512 : 1024)
  const camera = new PerspectiveCamera(28, 1, 0.1, 60)
  const centres = [0, 1, 2, 3].map(() => new Vector3())
  const v = new Vector3()

  let cw = 1, ch = 1
  const resize = () => {
    cw = Math.max(1, hero.clientWidth)
    ch = Math.max(1, hero.clientHeight)
    renderer.setPixelRatio(Math.min(devicePixelRatio || 1, dprCap) * quality)
    renderer.setSize(cw, ch, false)
    camera.aspect = cw / ch
    dirty = true
  }

  let shown = 0, tiltX = 0, tiltY = 0, tTiltX = 0, tTiltY = 0
  let dragYaw = 0, dragPitch = 0, velYaw = 0, dragging = false, moved = false
  let lastX = 0, lastY = 0, downX = 0, downY = 0, lastInteract = 0
  let dirty = true, running = false, visible = true, last = 0, raf = 0
  let active = -1

  const progress = () => {
    if (!root.classList.contains('board-live')) return 0
    const r = root.getBoundingClientRect(), span = r.height - innerHeight
    return span > 0 ? clamp01(-r.top / span) : 0
  }

  const draw = (p: number, now: number) => {
    const u = clamp01((p - 0.06) / 0.3)
    const b = smooth(0.1, 1, u)
    const portrait = ch > cw * 1.05
    board.setUnfold(u)
    pivot.rotation.set(
      lerp(0.36, -0.22, b) + tiltY * lerp(1, 0.4, b) + dragPitch,
      lerp(-0.62, 0, b) + tiltX * lerp(1, 0.4, b) + dragYaw,
      portrait ? (-Math.PI / 2) * b : 0,
    )
    catcher.visible = b < 0.35
    catcherMat.opacity = 0.32 * (1 - smooth(0, 0.35, b))

    // Frame: the closed carton fills the art column; the flat sheet fills the hero, clear of header and caption.
    const hr = hero.getBoundingClientRect()
    // side by side (desktop): the art column, as tall as the copy; stacked (phone): the art column down to the hint
    const ar = art.getBoundingClientRect(), cr = copy?.getBoundingClientRect()
    const beside = !!cr && ar.left >= cr.right - 1
    const fx = ar.left - hr.left, fw = ar.width
    const fy = beside && cr ? cr.top - hr.top - 24 : ar.top - hr.top
    const fh = Math.max(80, Math.min(beside && cr ? cr.height + 48 : ch - fy - 72, ch - 16 - fy))
    const top = 84, bottom = small ? 104 : 112, side = small ? 14 : 40
    const flat = { x: side, y: top, w: cw - side * 2, h: ch - top - bottom }
    const t = Math.tan((camera.fov * Math.PI) / 360)
    const d1 = (1.75 * ch) / (2 * t * Math.min(fw, fh) * 0.95)
    const sw = portrait ? H + W : TW, sh = portrait ? TW : H + W
    const d2 = Math.max((sw * ch) / (2 * t * flat.w), (sh * ch) / (2 * t * flat.h)) * 1.06
    camera.position.set(0, 0, lerp(d1, d2, b))
    const cx = lerp(fx + fw / 2, flat.x + flat.w / 2, b), cy = lerp(fy + fh / 2, flat.y + flat.h / 2, b)
    camera.setViewOffset(cw, ch, -(cx - cw / 2), -(cy - ch / 2), cw, ch)

    scene.updateMatrixWorld()
    for (let i = 0; i < 4; i++) board.centre(i, centres[i])
    story(board, (p - STEP0) / SEG, centres)
    board.shared.uTime.value = now / 1000
    renderer.render(scene, camera)

    // HTML layer: the copy fades as the carton opens; labels ride on their panels once the sheet is flat.
    if (copy) {
      const o = 1 - smooth(0.02, 0.14, p)
      copy.style.opacity = o.toFixed(3)
      copy.style.transform = `translateY(${(-24 * (1 - o)).toFixed(1)}px)`
      copy.style.visibility = o < 0.02 ? 'hidden' : ''
    }
    if (hint) hint.style.opacity = (active < 0 ? 1 - smooth(0.02, 0.08, p) : 0).toFixed(3)
    if (tap) tap.style.opacity = (active < 0 ? smooth(0.9, 1, u) * (1 - smooth(0.95, 1, p)) : 0).toFixed(3)
    const lr = list.getBoundingClientRect()
    const lo = smooth(0.85, 1, u)
    const s = (p - STEP0) / SEG
    items.forEach((li, i) => {
      v.copy(centres[i]).project(camera)
      const x = ((v.x + 1) / 2) * cw + hr.left - lr.left, y = ((1 - v.y) / 2) * ch + hr.top - lr.top
      li.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) translate(-50%, -50%)`
      li.style.opacity = lo.toFixed(3)
      li.style.visibility = lo < 0.02 ? 'hidden' : 'visible'
      li.classList.toggle('is-lit', s - i > 0.1)
    })
  }

  const choose = (i: number) => {
    active = i
    items.forEach((li, j) => li.classList.toggle('is-active', j === i))
    if (say) {
      say.textContent = items[i]?.querySelector('p')?.textContent ?? ''
      say.hidden = false
    }
    dirty = true
  }

  let acc = 0, frames = 0
  const tick = (now: number) => {
    if (!running) return
    raf = requestAnimationFrame(tick)
    const dt = Math.min(0.05, (now - last) / 1000)
    last = now
    const before = shown
    const target = progress()
    shown += (target - shown) * (1 - Math.exp(-dt * 7))
    if (Math.abs(target - shown) < 1e-4) shown = target
    const kt = 1 - Math.exp(-dt * 4)
    tiltX += (tTiltX - tiltX) * kt
    tiltY += (tTiltY - tiltY) * kt
    if (!dragging) {
      dragYaw += velYaw * dt
      velYaw *= Math.exp(-dt * 3)
      if (now - lastInteract > 1800) {
        dragYaw *= Math.exp(-dt * 1.1)
        dragPitch *= Math.exp(-dt * 1.1)
      }
    }
    const busy = dragging || dirty || shown !== before || Math.abs(velYaw) > 1e-3 || Math.abs(tTiltX - tiltX) > 1e-4
      || Math.abs(tTiltY - tiltY) > 1e-4 || Math.abs(dragYaw) > 1e-4 || Math.abs(dragPitch) > 1e-4
    if (!busy) return   // nothing moved: keep the last frame, spend no GPU
    dirty = false
    draw(shown, now)
    // adaptive resolution: if frames run long, drop the pixel ratio a step (never below 55%)
    acc += dt
    if (++frames >= 45) {
      if (acc / frames > 1 / 40 && quality > 0.55) { quality -= 0.15; resize() }
      acc = 0
      frames = 0
    }
  }

  const sync = () => {
    const should = visible && !document.hidden
    if (should && !running) { running = true; last = performance.now(); dirty = true; raf = requestAnimationFrame(tick) }
    else if (!should && running) { running = false; cancelAnimationFrame(raf) }
  }

  // Input: hover tilts gently (mouse), drag turns it (any pointer; vertical touch drags still scroll the page).
  const ray = new Raycaster(), ndc = new Vector2()
  const pick = (x: number, y: number) => {
    const r = canvas.getBoundingClientRect()
    ndc.set(((x - r.left) / r.width) * 2 - 1, -((y - r.top) / r.height) * 2 + 1)
    ray.setFromCamera(ndc, camera)
    const hit = ray.intersectObjects(board.meshes, false)[0]
    if (hit && typeof hit.object.userData.step === 'number') choose(hit.object.userData.step)
  }
  const onHover = (e: PointerEvent) => {
    if (e.pointerType !== 'mouse') return
    tTiltX = (e.clientX / innerWidth - 0.5) * 0.32
    tTiltY = (e.clientY / innerHeight - 0.5) * 0.18
  }
  const onDown = (e: PointerEvent) => {
    dragging = true
    moved = false
    downX = lastX = e.clientX
    downY = lastY = e.clientY
    velYaw = 0
    lastInteract = performance.now()
    canvas.setPointerCapture(e.pointerId)
  }
  const onMove = (e: PointerEvent) => {
    if (!dragging) return
    const dx = e.clientX - lastX, dy = e.clientY - lastY
    lastX = e.clientX
    lastY = e.clientY
    if (Math.abs(e.clientX - downX) + Math.abs(e.clientY - downY) > 6) moved = true
    dragYaw += dx * 0.009
    velYaw = dx * 0.54
    if (e.pointerType === 'mouse') dragPitch = Math.max(-0.5, Math.min(0.5, dragPitch + dy * 0.005))
    lastInteract = performance.now()
  }
  const onUp = (e: PointerEvent) => {
    if (!dragging) return
    dragging = false
    if (!moved) pick(e.clientX, e.clientY)
    lastInteract = performance.now()
  }
  const onCancel = () => { dragging = false }
  const onSummary = (i: number) => (e: Event) => {
    if (!root.classList.contains('board-live')) return
    e.preventDefault()
    choose(i)
  }
  const summaryHandlers = items.map((li, i) => {
    const h = onSummary(i)
    li.querySelector('summary')?.addEventListener('click', h)
    return h
  })
  addEventListener('pointermove', onHover, { passive: true })
  canvas.addEventListener('pointerdown', onDown)
  canvas.addEventListener('pointermove', onMove)
  canvas.addEventListener('pointerup', onUp)
  canvas.addEventListener('pointercancel', onCancel)
  const onResize = () => resize()
  const ro = new ResizeObserver(onResize)
  ro.observe(hero)
  const io = new IntersectionObserver(([e]) => { visible = e.isIntersecting; sync() })
  io.observe(root)
  document.addEventListener('visibilitychange', sync)

  resize()
  const ready = (async () => {
    draw(0, performance.now())
    await renderer.compileAsync(scene, camera)
    draw(0, performance.now())
    sync()
  })()

  return {
    ready,
    dispose() {
      running = false
      cancelAnimationFrame(raf)
      io.disconnect()
      ro.disconnect()
      document.removeEventListener('visibilitychange', sync)
      removeEventListener('pointermove', onHover)
      items.forEach((li, i) => li.querySelector('summary')?.removeEventListener('click', summaryHandlers[i]))
      renderer.dispose()
      renderer.forceContextLoss()
      canvas.remove()
    },
  }
}

/** The designed still (npm run export:board): the flat sheet, all four panels lit, the last red, a ripple arriving. */
export async function renderStill(canvas: HTMLCanvasElement, width: number, height: number) {
  const renderer = makeRenderer(canvas, true)
  renderer.setPixelRatio(1)
  renderer.setSize(width, height, false)
  const board = buildBoard(8, 30)
  const { scene, pivot, catcher } = makeScene(board, 2048)
  catcher.visible = false
  const camera = new PerspectiveCamera(26, width / height, 0.1, 60)
  board.setUnfold(1)
  pivot.rotation.set(-0.72, -0.2, 0.04)
  camera.position.set(0, 0, 9)
  scene.updateMatrixWorld()
  const centres = [0, 1, 2, 3].map((i) => board.centre(i, new Vector3()))
  story(board, 3.25, centres)
  // a ripple from panel 3 still travelling into panel 4, for the story
  board.shared.uRipO.value.copy(centres[2])
  board.shared.uRipR.value = centres[2].distanceTo(centres[3]) * 0.8
  board.shared.uRipA.value = 0.8
  // fit: measure the projected bounds and move the camera until the sheet spans ~90% of the frame. The export script
  // trims the transparent margin afterwards, so centring is not needed here.
  const box = new Box3().setFromObject(board.chain), corner = new Vector3()
  for (let pass = 0; pass < 3; pass++) {
    camera.updateMatrixWorld()
    let span = 0
    for (let k = 0; k < 8; k++) {
      corner.set(k & 1 ? box.max.x : box.min.x, k & 2 ? box.max.y : box.min.y, k & 4 ? box.max.z : box.min.z).project(camera)
      span = Math.max(span, Math.abs(corner.x), Math.abs(corner.y))
    }
    camera.position.z *= span / 0.9
  }
  await renderer.compileAsync(scene, camera)
  renderer.render(scene, camera)
}
