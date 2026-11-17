import type { PeoplePage } from './api'

/** Perfis já exibidos ficam na mesma ordem e mantêm seus dados durante a leitura. */
export function mergeDiscovery(previous: PeoplePage | null, incoming: PeoplePage, append: boolean, dismissed: readonly string[] = []): PeoplePage {
  if (dismissed.length) {
    const excluded = new Set(dismissed)
    incoming = { ...incoming, items: incoming.items.filter(person => !excluded.has(person.id)) }
    if (previous) previous = { ...previous, items: previous.items.filter(person => !excluded.has(person.id)) }
  }
  if (!previous?.items.length) return incoming
  const known = new Set(previous.items.map(person => person.id))
  const items = [...previous.items, ...incoming.items.filter(person => {
    if (known.has(person.id)) return false
    known.add(person.id)
    return true
  })]
  return {
    ...(append ? incoming : previous), items,
    likes_remaining: incoming.likes_remaining,
  }
}
