import { describe, expect, it } from 'vitest'
import cases from '../../../fixtures/inr_cases.json'
import { compactFor } from './format'
import { formatLakhWords, formatPaise, MINUS, type MoneyLang } from './money'

const K = /\d(\.\d)?k\b/i

describe('money.ts passes the shared table (fixtures/inr_cases.json, also checked by tests/test_format_inr.py)', () => {
  it.each(cases.format_paise)('formatPaise $paise', (c: { paise: number; sign?: boolean; text: string }) => {
    expect(formatPaise(c.paise, { sign: c.sign })).toBe(c.text)
  })
  it.each(cases.lakh_words)('formatLakhWords $paise $lang', (c: { paise: number; lang: string; text: string }) => {
    expect(formatLakhWords(c.paise, c.lang as MoneyLang)).toBe(c.text)
  })
})

describe('money rules', () => {
  it('rejects non-integer paise', () => {
    expect(() => formatPaise(1.5)).toThrow(RangeError)
    expect(() => formatPaise(Number.NaN)).toThrow(RangeError)
    expect(() => formatLakhWords(Number.POSITIVE_INFINITY)).toThrow(RangeError)
  })
  it('uses the true minus and en-IN grouping', () => {
    expect(formatPaise(-100)).toBe(`${MINUS}₹1`)
    expect(formatPaise(-100)).not.toContain('-')
    expect(formatPaise(10_00_000_00)).toBe('₹10,00,000')
  })
  it('never prints a "k" amount, legacy compact() aside', () => {
    for (const paise of [50_000_00, 1_250_00, 99_999_00, 1_39_550_00, -38_000_00, 7_25_00_000_00]) {
      expect(formatPaise(paise)).not.toMatch(K)
      expect(formatLakhWords(paise)).not.toMatch(K)
      expect(compactFor(paise, 'A')).not.toMatch(K)
    }
  })
  it('rebrand axis labels use words or full figures; legacy keeps its shorthand', () => {
    expect(compactFor(50_000_00, 'A')).toBe('₹50,000')
    expect(compactFor(1_39_550_00, 'B')).toBe('₹1.39 lakh')
    expect(compactFor(-2_400_000_000, 'C')).toBe(`${MINUS}₹2.4 crore`)
    expect(compactFor(50_000_00, 'legacy')).toBe('₹50k')
  })
})
