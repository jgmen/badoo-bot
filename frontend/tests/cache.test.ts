import assert from 'node:assert/strict'
import test from 'node:test'
import { cacheValidation, clearCache, markCacheStale, readCache, writeCache } from '../src/connected/cache'
import { query } from '../src/connected/query'
import { freshFor } from '../src/connected/queryPolicy'
import { mergeDiscovery } from '../src/connected/discovery'
import { preferAvailablePhoto, likesLocation } from '../src/connected/likesPresentation'
import type { PeoplePage, Person } from '../src/connected/api'

test('cache, continuidade e proteção dos feeds', async t => {
  const stored = new Map<string, string>()
  const originalNow = Date.now, originalFetch = globalThis.fetch
  let now = 1_000_000
  Object.assign(globalThis, {
    sessionStorage: { getItem: (key: string) => stored.get(key) ?? null, setItem: (key: string, value: string) => stored.set(key, value), removeItem: (key: string) => stored.delete(key) },
    window: { setTimeout: (callback: () => void, delay: number) => setTimeout(callback, delay).unref() },
  })
  Date.now = () => now
  const person = (id: string) => ({ id, name: id }) as Person
  const page = (ids: string[], next_cursor: string | null = null): PeoplePage => ({ items: ids.map(person), next_cursor, next_offset: null, has_more: !!next_cursor, likes_remaining: 10 })
  try {
    await t.test('cada recurso respeita seu próprio prazo, inclusive o limite exato', async () => {
      const cases: [string, number][] = [['me', 600_000], ['encounters', 300_000], ['nearby', 120_000], ['likes', 30_000], ['connections', 15_000], ['messages?person_id=a', 5_000], ['agent/settings', 300_000], ['agent/models', 60_000]]
      for (const [path, duration] of cases) {
        clearCache()
        let calls = 0
        globalThis.fetch = async () => Response.json({ version: ++calls })
        assert.equal(freshFor(path), duration)
        await query(path, '')
        now += duration - 1
        await query(path, '')
        assert.equal(calls, 1, path)
        now += 1
        await query(path, '')
        assert.equal(calls, 2, path)
      }
    })

    await t.test('alterações locais não renovam a validação nem o prazo de retenção', async () => {
      clearCache()
      globalThis.fetch = async () => Response.json(page(['a']))
      await query<PeoplePage>('nearby', '')
      const validated = cacheValidation('nearby')!.at
      now += 30_000
      writeCache('nearby', page(['a', 'b']))
      assert.equal(cacheValidation('nearby')!.at, validated)
      const raw = JSON.parse(stored.get('badoo:views:v1')!)
      assert.equal(raw.nearby.savedAt, validated)
      now = validated + 15 * 60_000
      assert.equal(readCache('nearby'), null)
    })

    await t.test('uma única consulta pendente por recurso, com conclusão no cache', async () => {
      clearCache()
      let finish!: (response: Response) => void
      let calls = 0
      globalThis.fetch = () => { calls++; return new Promise(resolve => { finish = resolve }) }
      const first = query('encounters', '')
      assert.equal(query('encounters', ''), first)
      assert.equal(query('encounters', '', { force: true }), first)
      assert.equal(calls, 1)
      finish(Response.json(page(['a'])))
      await first
      assert.deepEqual(readCache('encounters'), page(['a']))
    })

    await t.test('resposta anterior a uma ação não repovoa o cache, mesmo se o transporte ignorar cancelamento', async () => {
      clearCache()
      let finish!: (response: Response) => void
      globalThis.fetch = () => new Promise(resolve => { finish = resolve })
      const pending = query('encounters', '')
      const rejected = assert.rejects(pending, { name: 'AbortError' })
      markCacheStale('encounters')
      writeCache('encounters', page([]))
      finish(Response.json(page(['perfil-já-votado'])))
      await rejected
      assert.deepEqual(readCache('encounters'), page([]))
    })

    await t.test('falhas permitem nova tentativa e atualizar ignora o prazo de frescor', async () => {
      clearCache()
      let calls = 0
      globalThis.fetch = async () => ++calls === 1 ? Response.json({ error: { message: 'Falhou' } }, { status: 503 }) : Response.json(page(['a']))
      await assert.rejects(query('nearby', ''))
      await query('nearby', '')
      await query('nearby', '', { force: true })
      assert.equal(calls, 3)
    })

    await t.test('revalidação não remove, reordena ou modifica perfis existentes e preserva o cursor já carregado', () => {
      const previous = page(['a', 'b', 'c'], 'pagina-3')
      const incoming = page(['c', 'd', 'd', 'a'], 'pagina-2')
      incoming.items[0].name = 'Nome alterado no backend'
      const result = mergeDiscovery(previous, incoming, false)
      assert.deepEqual(result.items.map(p => p.id), ['a', 'b', 'c', 'd'])
      assert.equal(result.items[2], previous.items[2])
      assert.equal(result.next_cursor, 'pagina-3')
      assert.equal(mergeDiscovery(previous, incoming, true).next_cursor, 'pagina-2')
      assert.equal(mergeDiscovery(null, incoming, false), incoming)
      assert.equal(mergeDiscovery(page([]), incoming, false), incoming)
      assert.deepEqual(mergeDiscovery(page([]), page(['votado', 'novo']), false, ['votado']).items.map(p => p.id), ['novo'])
    })

    await t.test('respostas fora de ordem acrescentam perfis sem perder o contexto existente', async () => {
      clearCache()
      writeCache('nearby', page(['em-leitura'], 'pagina-2'))
      const responses = new Map<string, (value: Response) => void>()
      globalThis.fetch = input => new Promise(resolve => { responses.set(String(input), resolve) })
      const options = { cacheKey: 'nearby', merge: (old: PeoplePage | null, incoming: PeoplePage) => mergeDiscovery(old, incoming, false) }
      const first = query<PeoplePage>('nearby', '', options)
      const second = query<PeoplePage>('nearby?cursor=pagina-2', '', options)
      responses.get('/api/v1/nearby?cursor=pagina-2')!(Response.json(page(['novo-b'])))
      await second
      responses.get('/api/v1/nearby')!(Response.json(page(['novo-a'])))
      await first
      assert.deepEqual(readCache<PeoplePage>('nearby')!.items.map(p => p.id), ['em-leitura', 'novo-b', 'novo-a'])
    })
  } finally {
    clearCache()
    Date.now = originalNow
    globalThis.fetch = originalFetch
  }
})


test('Curtidas usa fotos nítidas já disponíveis apenas para o mesmo perfil', () => {
  const liked = { id: 'one', name: 'Pessoa', blurred: true, image_url: '/censored.jpg', age: null, city: null, details: [{ name: 'Localização', value: 'São Gonçalo' }] } as Person
  const clear = { ...liked, blurred: false, image_url: '/available.jpg', photos: [{ id: 'photo', url: '/available.jpg' }], age: 30 }
  assert.equal(preferAvailablePhoto(liked, [{ ...clear, id: 'other' }]), liked)
  assert.equal(preferAvailablePhoto(liked, [{ ...clear, blurred: true }]), liked)
  assert.equal(preferAvailablePhoto(liked, []), liked)
  const resolved = preferAvailablePhoto(liked, [clear])
  assert.equal(resolved.image_url, '/available.jpg')
  assert.equal(resolved.age, 30)
  assert.equal(liked.image_url, '/censored.jpg', 'Não modifica o objeto/cache original')
  assert.equal(preferAvailablePhoto(clear, [liked]), clear)
  assert.equal(likesLocation(liked), 'São Gonçalo')
})
