// Cache por aba, sem chaves de acesso. A sessão é validada antes de restaurá-lo.
const STORAGE_KEY = 'badoo:views:v1'
const MAX_AGE = 15 * 60 * 1000
const MAX_ENTRIES = 30
const MAX_SIZE = 2_000_000
type Entry = { savedAt: number; data: unknown; validated?: { path: string; at: number } }
let entries: Record<string, Entry> | undefined
const invalidationListeners = new Set<(keys: string[] | null) => void>()

export function onCacheInvalidation(listener: (keys: string[] | null) => void) {
  invalidationListeners.add(listener)
}

function prune(source: Record<string, Entry>) {
  return Object.fromEntries(Object.entries(source)
    .filter(([, entry]) => entry && typeof entry.savedAt === 'number' && entry.savedAt <= Date.now() && Date.now() - entry.savedAt < MAX_AGE && entry.data != null)
    .sort((a, b) => b[1].savedAt - a[1].savedAt).slice(0, MAX_ENTRIES))
}

function snapshot() {
  if (!entries) {
    try {
      const stored = JSON.parse(sessionStorage.getItem(STORAGE_KEY) ?? '{}')
      entries = stored && typeof stored === 'object' && !Array.isArray(stored) ? prune(stored) : {}
    } catch { entries = {} }
  }
  entries = prune(entries)
  return entries
}

export function readCache<T>(key: string): T | null {
  return (snapshot()[key]?.data as T | undefined) ?? null
}

export function cacheValidation(key: string) {
  return snapshot()[key]?.validated
}

export function sameData(a: unknown, b: unknown): boolean {
  if (a === b) return true
  if (a === null || b === null || typeof a !== 'object' || typeof b !== 'object') return false
  if (Array.isArray(a) || Array.isArray(b)) {
    return Array.isArray(a) && Array.isArray(b) && a.length === b.length && a.every((value, index) => sameData(value, b[index]))
  }
  const left = a as Record<string, unknown>, right = b as Record<string, unknown>
  const keys = Object.keys(left)
  return keys.length === Object.keys(right).length && keys.every(key => Object.hasOwn(right, key) && sameData(left[key], right[key]))
}

function persist() {
  const current = snapshot()
  try {
    let serialized = JSON.stringify(current)
    while (serialized.length > MAX_SIZE && Object.keys(current).length) {
      delete current[Object.keys(current).at(-1)!]
      serialized = JSON.stringify(current)
    }
    sessionStorage.setItem(STORAGE_KEY, serialized)
  } catch {
    // Storage bloqueado/cheio: a navegação continua usando o cache em memória.
    try { sessionStorage.removeItem(STORAGE_KEY) } catch { /* indisponível */ }
  }
}

export function writeCache(key: string, data: unknown, validatedPath?: string) {
  const current = snapshot()
  const old = current[key]
  current[key] = {
    savedAt: validatedPath ? Date.now() : old?.savedAt ?? Date.now(), data,
    validated: validatedPath ? { path: validatedPath, at: Date.now() } : old?.validated,
  }
  persist()
}

/** Descarta consultas anteriores à ação, mantendo o contexto visível no cache. */
export function markCacheStale(...keys: string[]) {
  invalidationListeners.forEach(listener => listener(keys))
  const current = snapshot()
  keys.forEach(key => { if (current[key]) delete current[key].validated })
  persist()
}

export function invalidateCache(...keys: string[]) {
  invalidationListeners.forEach(listener => listener(keys))
  const current = snapshot()
  keys.forEach(key => { delete current[key] })
  persist()
}

export function clearCache() {
  invalidationListeners.forEach(listener => listener(null))
  entries = {}
  try { sessionStorage.removeItem(STORAGE_KEY) } catch { /* indisponível */ }
}
