// Strings per language. /kn/ is published only when every Kannada string has been written by a native writer
// (no value still starts with TODO_NATIVE). scripts/check-kn.mjs reports the count before each build.
import en from '../i18n/en.json'
import kn from '../i18n/kn.json'

export const strings = { en, kn } as const

export function countTodo(value: unknown): number {
  if (typeof value === 'string') return value.includes('TODO_NATIVE') ? 1 : 0
  if (Array.isArray(value)) return value.reduce((n, v) => n + countTodo(v), 0)
  // keys starting with _ are notes for translators, not page text
  if (value && typeof value === 'object') return Object.entries(value).reduce((n: number, [k, v]) => (k.startsWith('_') ? n : n + countTodo(v)), 0)
  return 0
}

export const hasKannada = countTodo(kn) === 0
