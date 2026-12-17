import { describe, expect, it } from 'vitest'
import { BRAND, isRebrand, parseBrand } from './brand'

describe('brand switch', () => {
  it('accepts the three directions in any case', () => {
    expect(parseBrand('A')).toBe('A')
    expect(parseBrand('b')).toBe('B')
    expect(parseBrand(' c ')).toBe('C')
  })
  it('falls back to legacy for anything else, so a typo can never ship a half-rebranded UI', () => {
    for (const raw of [undefined, '', 'legacy', 'D', 'kraft', 'AB']) expect(parseBrand(raw)).toBe('legacy')
  })
  it('defaults to legacy when VITE_BRAND is not set', () => {
    expect(BRAND).toBe('legacy')
    expect(isRebrand()).toBe(false)
  })
})
