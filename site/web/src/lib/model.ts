// The whole sum behind the site. One sample factory, January 2027. Nothing on screen is scripted: every figure comes from here.
import factory from '../data/factory.json' with { type: 'json' }

export const { limit: LIMIT, lot: LOT, due: DUE, buy: BUY, late: LATE, amount: AMOUNT, start: START } = factory
const OTHER: Record<string, number> = factory.other
export const DAYS = Array.from({ length: 21 }, (_, i) => i + 11)

const WEEK = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
export const weekday = (d: number) => WEEK[(d + 4) % 7]
export const date = (d: number) => `${weekday(d)} ${d} January`
export const inr = (n: number) => '₹' + Math.abs(Math.round(n)).toLocaleString('en-IN')
export const room = (n: number) => `${inr(n)} ${n >= 0 ? 'left' : 'over'}`
/** SO-0112, never broken over two lines */
export const ORDER = 'SO\u2060-\u20600112'

/** How much of the bank limit is used at the close of each day, if the payment comes `late` days late and the steel is bought on day `buy`. Borrowed `cash` goes back on day `back`. */
export function used(amount: number, late: number, buy = BUY, cash = 0, back = 0): number[] {
  let u = START
  return DAYS.map((d) => {
    u += (OTHER[d] || 0) + (d === buy ? LOT : 0)
    return u + (d >= DUE && d < DUE + late ? amount : 0) - (d >= BUY && d < back ? cash : 0)
  })
}

/** First day the steel fits and the account stays under the limit from then on. */
function steelDay(amount: number, late: number): number {
  for (let b = BUY; b <= 31; b++) if (used(amount, late, b).every((v, i) => DAYS[i] < b || v <= LIMIT)) return b
  throw new Error('The steel does not fit in January')
}

export function outcome(amount: number, late: number) {
  const over = used(amount, late)[BUY - 11] - LIMIT, buy = steelDay(amount, late)
  return { over, buy, slip: buy - BUY }
}
export type Outcome = ReturnType<typeof outcome>
/** What comes into the account on a day: the other money expected, and the late payment if it lands that day. This is why waiting works. */
export const comesIn = (day: number, amount: number, late: number) => Math.max(0, -(OTHER[day] || 0)) + (day === DUE + late ? amount : 0)
export const comesInOn = (day: number, amount: number, late: number) => `${inr(comesIn(day, amount, late))} comes in on ${day}\u00a0January`

// ---- The three answers for the sample factory
export const GAP = outcome(AMOUNT, LATE)
export const NONE = used(AMOUNT, LATE)
/** Arranged cash is needed only while the account would be over the limit without it. */
export const BACK = DAYS[NONE.findLastIndex((u) => u > LIMIT) + 1]
export type Way = 'cash' | 'chase' | 'hold'
export const WAY: Record<Way, number[]> = { cash: used(AMOUNT, LATE, BUY, GAP.over, BACK), chase: used(AMOUNT, BUY - DUE), hold: used(AMOUNT, LATE, GAP.buy) }

// ---- The stock statement. Margins are sample bank terms; every bank sets its own.
export type Figures = { stock: number; cred: number; debt: number; age: number }
export const USED_TODAY = used(0, 0)[3]
export function statement(f: Figures) {
  const stock = Math.max(0, f.stock - f.cred) * 0.75, debt = f.debt * 0.6, power = stock + debt
  const old = f.age > 3, open = Math.min(LIMIT, power), left = open - USED_TODAY
  return { stock, debt, power, old, open, left, bad: old || left < 0 }
}
export function verdict(f: Figures) {
  const s = statement(f)
  if (s.old) return { head: 'Too old to rely on.', why: 'Under RBI rules, borrowing against a stock statement older than three months makes the account irregular.' }
  if (s.left < 0) return { head: `${inr(s.left)} over what the bank allows.`, why: `The client has used ${inr(USED_TODAY)}. Drawing power is only ${inr(s.power)}.` }
  return { head: `${inr(s.left)} is still free.`, why: `The client has used ${inr(USED_TODAY)} of ${inr(s.open)}. The bank lends the lower of drawing power and limit.` }
}
