import strings from './strings.json' with { type: 'json' }
import { AMOUNT, BACK, BUY, GAP, LATE, ORDER, comesIn, date, inr } from '../lib/model.ts'

export type Lang = 'en' | 'kn' | 'hi'
const values: Record<string, string | number> = { over: inr(GAP.over), money: inr(comesIn(GAP.buy, AMOUNT, LATE)), order: ORDER, days: BACK - BUY, back: BACK, backDate: date(BACK), buy: GAP.buy, buyDate: date(GAP.buy) }
const fill = <T,>(x: T): T => JSON.parse(JSON.stringify(x), (_, v) => (typeof v === 'string' ? v.replace(/\{(\w+)\}/g, (_m, k) => String(values[k])) : v))
export const SAY = { en: fill(strings.en), kn: fill(strings.kn), hi: fill(strings.hi) }
export const NAMES = strings.names
