import { describe, expect, it } from 'vitest'
import { dictionaries } from './i18n'

type Tree = { [key: string]: string | Tree }

function flatten(tree: Tree, prefix = ''): Record<string, string> {
  const out: Record<string, string> = {}
  for (const [key, value] of Object.entries(tree)) {
    const path = prefix ? `${prefix}.${key}` : key
    if (typeof value === 'string') out[path] = value
    else Object.assign(out, flatten(value, path))
  }
  return out
}

const en = flatten(dictionaries.en as Tree)
const placeholders = (text: string) => [...text.matchAll(/\{\{\s*(\w+)\s*\}\}/g)].map((m) => m[1]).sort()
const tags = (text: string) => [...text.matchAll(/<\/?(\w+)>/g)].map((m) => m[0]).sort()

describe.each(['ta', 'hi', 'kn'] as const)('%s dictionary', (lang) => {
  const other = flatten(dictionaries[lang] as Tree)

  it('has every English key and no extras', () => {
    expect(Object.keys(other).sort()).toEqual(Object.keys(en).sort())
  })

  it('has no empty strings', () => {
    expect(Object.entries(other).filter(([, text]) => !text.trim()).map(([key]) => key)).toEqual([])
  })

  it('uses the same interpolation placeholders as English', () => {
    const mismatched = Object.keys(en).filter((key) => JSON.stringify(placeholders(en[key])) !== JSON.stringify(placeholders(other[key] ?? '')))
    expect(mismatched).toEqual([])
  })

  it('keeps the same markup tags as English (used by <Trans>)', () => {
    const mismatched = Object.keys(en).filter((key) => JSON.stringify(tags(en[key])) !== JSON.stringify(tags(other[key] ?? '')))
    expect(mismatched).toEqual([])
  })
})
