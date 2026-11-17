import { request } from './api'
import { cacheValidation, onCacheInvalidation, readCache, writeCache } from './cache'
import { freshFor } from './queryPolicy'

type Query = { cacheKey: string; controller: AbortController; promise: Promise<unknown>; completedAt: number | null }
const queries = new Map<string, Query>()

onCacheInvalidation(keys => {
  for (const [key, query] of queries) {
    if (keys === null || keys.includes(query.cacheKey)) {
      query.controller.abort()
      queries.delete(key)
    }
  }
})

/** A consulta pertence ao recurso, não à tela que está aberta no momento. */
export function query<T>(path: string, token: string, options: {
  cacheKey?: string
  force?: boolean
  merge?: (previous: T | null, result: T) => T
} = {}): Promise<T> {
  const cacheKey = options.cacheKey ?? path
  const freshness = freshFor(path)
  // A credencial participa apenas do índice em memória, nunca do storage.
  const key = JSON.stringify([token, path, cacheKey])
  const existing = queries.get(key)
  if (existing) {
    if (existing.completedAt === null) return existing.promise as Promise<T>
    const cached = readCache<T>(cacheKey)
    if (!options.force && cached !== null && Date.now() - existing.completedAt < freshness) return Promise.resolve(cached)
    queries.delete(key)
  }
  const validation = cacheValidation(cacheKey)
  const cached = readCache<T>(cacheKey)
  if (!options.force && cached !== null && validation?.path === path && Date.now() - validation.at < freshness) return Promise.resolve(cached)
  const controller = new AbortController()
  const pending: Query = { cacheKey, controller, completedAt: null, promise: Promise.resolve() }
  pending.promise = request<T>(path, token, controller.signal).then(result => {
    // Logout/invalidação impede que respostas antigas repovoem o cache.
    if (controller.signal.aborted || queries.get(key) !== pending) throw new DOMException('Consulta invalidada', 'AbortError')
    const data = options.merge ? options.merge(readCache<T>(cacheKey), result) : result
    writeCache(cacheKey, data, path)
    pending.completedAt = Date.now()
    window.setTimeout(() => { if (queries.get(key) === pending) queries.delete(key) }, freshness)
    return data
  }).catch(error => {
    if (queries.get(key) === pending) queries.delete(key)
    throw error
  })
  queries.set(key, pending)
  return pending.promise as Promise<T>
}
