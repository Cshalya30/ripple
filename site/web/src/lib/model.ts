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
export const BACK = DAYS[NONE.map((u) => u > LIMIT).lastIndexOf(true) + 1]
export type Way = 'cash' | 'chase' | 'hold'
export const WAY: Record<Way, number[]> = { cash: used(AMOUNT, LATE, BUY, GAP.over, BACK), chase: used(AMOUNT, BUY - DUE), hold: used(AMOUNT, LATE, GAP.buy) }

export const USED_TODAY = used(0, 0)[3]

// ---- Ready to ask the bank: its own 12-month sum, apart from the daily one above. The same steps as backend/app/services/ask_bank.py; tests/test_sample_factory.py compares the two.
export const YEAR = factory.year
const whole = (paise: bigint) => ((paise + 50n) / 100n) * 100n, floor = (a: bigint, b: bigint) => (a >= 0n ? a / b : -((-a + b - 1n) / b))
const MONTH = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
export const HABIT = { buyers: Math.round((YEAR.debtors * 30) / YEAR.sales), stock: Math.round((YEAR.stock * 30) / YEAR.sales) }
export type Guess = { growth: number; buyers: number; stock: number }
export function year(g: Guess) {
  const p = (n: number) => BigInt(n) * 100n, sales = p(YEAR.sales), own = p(YEAR.stock + YEAR.debtors - YEAR.suppliers - YEAR.used)
  const [y, m] = YEAR.from.split('-').map(Number)
  const months = Array.from({ length: 12 }, (_, i) => {
    const grown = whole(floor(sales * BigInt(1200 + g.growth * (i + 1)), 1200n))
    const part = (now: number, was: number, days: number) => whole(days === was ? (p(now) * grown) / sales : (grown * BigInt(days)) / 30n)
    const need = part(YEAR.stock, HABIT.stock, g.stock) + part(YEAR.debtors, HABIT.buyers, g.buyers) - whole((p(YEAR.suppliers) * grown) / sales) - own
    const at = m + i // January is month 1, so the first month shown is the one after it
    return { name: MONTH[at % 12], year: y + Math.floor(at / 12), bank: Number((need > 0n ? need : 0n) / 100n) }
  })
  const most = months.reduce((a, b) => (b.bank > a.bank ? b : a)), over = months.find((x) => x.bank > LIMIT)
  return { months, most, over, more: Math.max(0, most.bank - LIMIT) }
}
