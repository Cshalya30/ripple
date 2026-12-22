import type { Role } from './types'

/** The business's own money people. A CA is not one of them: a CA sees statements only, and only of businesses that let them in. */
export const isFinance = (role: Role) => role === 'OWNER' || role === 'ACCOUNTANT'
export const homeFor = (role: Role) => (role === 'CA' ? '/app/clients' : role === 'SUPERVISOR' ? '/app/orders' : '/app/today')
