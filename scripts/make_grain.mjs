#!/usr/bin/env node
// Generates the brand's texture tiles as small indexed PNGs (no dependencies; deterministic, so the same bytes come
// out on every machine and the web, the deck exports and Canva all share one grain):
//   grain-128.png  film grain: luminance-neutral specks (white and black at low alpha), seamless 128×128
//   fibre-240.png  kraft fibre (direction A): horizontal streaks, warm brown, seamless 240×240
// Why not the SVG feTurbulence data URI from the research recipe: it renders differently per browser (Safari vs
// Chrome), it is colour noise unless desaturated, and with soft-light on a near-black field it is nearly invisible.
// A pre-rendered tile composited normally gives the same visible grain on dark and light, everywhere.
//
// Usage: node scripts/make_grain.mjs [outDir]   (default frontend/src/brand/assets)
import { mkdirSync, writeFileSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { deflateSync } from 'node:zlib'

const outDir = resolve(process.argv[2] ?? 'frontend/src/brand/assets')
mkdirSync(outDir, { recursive: true })

// Small seeded PRNG (mulberry32) and a Gaussian from two uniforms.
function rng(seed) {
  let a = seed >>> 0
  return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296 }
}
function gauss(r) { return Math.sqrt(-2 * Math.log(r() || 1e-9)) * Math.cos(2 * Math.PI * r()) }

const CRC = new Int32Array(256).map((_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; return c })
function crc32(buf) { let c = -1; for (const b of buf) c = CRC[(c ^ b) & 0xff] ^ (c >>> 8); return (c ^ -1) >>> 0 }
function chunk(type, data) {
  const len = Buffer.alloc(4); len.writeUInt32BE(data.length)
  const body = Buffer.concat([Buffer.from(type, 'ascii'), data])
  const crc = Buffer.alloc(4); crc.writeUInt32BE(crc32(body))
  return Buffer.concat([len, body, crc])
}
// Indexed PNG: palette [[r,g,b,a], ...] (≤16 entries → 4 bits per pixel), pixels = palette indices.
function indexedPng(w, h, palette, pixels) {
  const bits = palette.length <= 4 ? 2 : palette.length <= 16 ? 4 : 8
  const perByte = 8 / bits, stride = Math.ceil(w / perByte)
  const raw = Buffer.alloc((stride + 1) * h)
  for (let y = 0; y < h; y++) {
    raw[y * (stride + 1)] = 0 // filter: none (noise doesn't predict)
    for (let x = 0; x < w; x++) {
      const i = y * (stride + 1) + 1 + Math.floor(x / perByte)
      raw[i] |= pixels[y * w + x] << (8 - bits * (1 + (x % perByte)))
    }
  }
  const ihdr = Buffer.alloc(13)
  ihdr.writeUInt32BE(w, 0); ihdr.writeUInt32BE(h, 4); ihdr[8] = bits; ihdr[9] = 3; ihdr[10] = 0; ihdr[11] = 0; ihdr[12] = 0
  return Buffer.concat([
    Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]),
    chunk('IHDR', ihdr),
    chunk('PLTE', Buffer.from(palette.flatMap(([r, g, b]) => [r, g, b]))),
    chunk('tRNS', Buffer.from(palette.map(([, , , a]) => a))),
    chunk('IDAT', deflateSync(raw, { level: 9 })),
    chunk('IEND', Buffer.alloc(0)),
  ])
}

// --- Film grain: per-pixel Gaussian, quantised into 7 levels (3 black, transparent, 3 white). Neutral on average,
// so it never shifts the gradient's colour, only adds tooth. Final strength is set in CSS (--grain-opacity).
{
  const W = 128, r = rng(20261217)
  const palette = [[0, 0, 0, 150], [0, 0, 0, 90], [0, 0, 0, 40], [0, 0, 0, 0], [255, 255, 255, 40], [255, 255, 255, 90], [255, 255, 255, 150]]
  const px = new Uint8Array(W * W)
  for (let i = 0; i < px.length; i++) {
    const g = gauss(r) // ~N(0,1)
    px[i] = Math.max(0, Math.min(6, Math.round(g * 1.25) + 3))
  }
  const png = indexedPng(W, W, palette, px)
  writeFileSync(join(outDir, 'grain-128.png'), png)
  console.log(`grain-128.png  ${png.length} bytes`)
}

// --- Kraft fibre (direction A): short horizontal streaks of warm brown, like the tooth of kraft liner under a lamp.
// Each streak is a run of pixels along x with a soft alpha; the tile wraps on both axes.
{
  const W = 240, r = rng(7)
  const alpha = new Float32Array(W * W)
  for (let n = 0; n < 900; n++) {
    const y = Math.floor(r() * W), x0 = Math.floor(r() * W), len = 6 + Math.floor(r() ** 2 * 40), a = 0.25 + r() * 0.75
    for (let k = 0; k < len; k++) {
      const fade = Math.sin((Math.PI * (k + 0.5)) / len)
      const x = (x0 + k) % W
      alpha[y * W + x] = Math.min(1, alpha[y * W + x] + a * fade)
    }
  }
  const palette = [[139, 97, 51, 0], [139, 97, 51, 40], [139, 97, 51, 85], [139, 97, 51, 140]] // #8B6133 (kraft, darker)
  const px = new Uint8Array(W * W)
  for (let i = 0; i < px.length; i++) px[i] = alpha[i] < 0.15 ? 0 : alpha[i] < 0.45 ? 1 : alpha[i] < 0.75 ? 2 : 3
  const png = indexedPng(W, W, palette, px)
  writeFileSync(join(outDir, 'fibre-240.png'), png)
  console.log(`fibre-240.png  ${png.length} bytes`)
}
