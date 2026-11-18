import { useEffect, useLayoutEffect, useRef, useState, type FormEvent } from 'react'
import { Icon, type IconName } from '../components/Icon'
import { Modal } from '../components/Modal'
import { LoadingState } from '../components/LoadingState'
import { ApiError, del, post, request, type LikesStatus, type PeoplePage, type Person, type Photo, type VoteResult } from './api'
import { PhotoGallery, RemoteImage } from './PhotoGallery'
import { ProfileCard, Picture, Identity, Details } from './ProfileCard'
import { Conversation } from './Conversation'
import { SearchSettingsModal } from './SearchSettings'
import { AgentPage } from './AgentPage'
import { AutolikePage } from './AutolikePage'
import { SearchPage } from './SearchPage'
import { AgentActivity } from './AgentActivity'
import type { Draft } from './agent'
import { clearCache, invalidateCache, markCacheStale, readCache, sameData, writeCache } from './cache'
import { useDataTransition } from './useDataTransition'
import { query } from './query'
import { mergeDiscovery } from './discovery'
import { preferAvailablePhoto, likesLocation } from './likesPresentation'

type Page = 'nearby' | 'encounters' | 'likes' | 'connections' | 'agent' | 'autolike' | 'search' | 'me'
const isTool = (page: Page) => page === 'agent' || page === 'autolike' || page === 'search'
const titleOf = (page: Page) => page === 'search' ? 'Busca avançada' : navigation.find(item => item.page === page)?.title ?? 'Perfil'
const isDiscovery = (page: Page) => page === 'nearby' || page === 'encounters'
type DiscoveryView = { focusId: string | null; search: string; scrollTop: number }
type DiscoveryContext = DiscoveryView & { data: PeoplePage | null; selected: Person | null }
const navigation: { page: Page; title: string; icon: IconName }[] = [
  { page: 'nearby', title: 'Por perto', icon: 'nearby' },
  { page: 'encounters', title: 'Encontros', icon: 'cards' },
  { page: 'likes', title: 'Curtidas', icon: 'likes' },
  { page: 'connections', title: 'Conversas', icon: 'chat' },
  { page: 'agent', title: 'Agente', icon: 'flash' },
  { page: 'autolike', title: 'Autolike', icon: 'gauge' },
  { page: 'me', title: 'Perfil', icon: 'person' },
]

const LIKES_SOURCE: Record<LikesStatus['source'], string> = {
  badoo: 'informado pelo Badoo',
  learned: 'limite aprendido quando a cota acabou',
  estimated: 'limite estimado; o Badoo não informa mais a cota',
}

function LikesMeter({ likes }: { likes: LikesStatus }) {
  const used = Math.min(likes.used_today, likes.limit)
  return <details className={`real-likes ${likes.reached || !likes.remaining ? 'empty' : ''}`}>
    <summary aria-label={`${likes.remaining} likes restantes hoje. Ver detalhes da cota`}>
      <Icon name="heart" size={15} filled /><strong>{likes.remaining}</strong><span>/{likes.limit}</span>
    </summary>
    <div className="real-likes-popover">
      <div className="real-likes-head">
        <Icon name="heart" size={18} filled />
        <strong>{likes.reached ? 'Seus likes acabaram por hoje' : `${likes.remaining} likes restantes hoje`}</strong>
        <span>{likes.used_today} / {likes.limit}</span>
      </div>
      <div className="real-likes-bar" role="progressbar" aria-label="Likes usados hoje" aria-valuemin={0} aria-valuemax={likes.limit} aria-valuenow={used}><i style={{ width: `${likes.limit ? (used / likes.limit) * 100 : 100}%` }} /></div>
      <small>{LIKES_SOURCE[likes.source]}. Conta os likes dados por aqui; os do app do celular não entram.</small>
    </div>
  </details>
}

function ErrorNotice({ error, retry }: { error: Error; retry?: () => void }) {
  return <div className="real-error" role="alert"><Icon name="info" size={23} /><p>{error.message}</p>{retry && <button className="outline-button" onClick={retry}>Tentar novamente</button>}</div>
}

export function ConnectedApp({ onDisconnect, remembered = false }: { onDisconnect: () => void; remembered?: boolean }) {
  // A chave fica só na memória. "Lembrar" troca a chave por um cookie HttpOnly
  // de sessão (o JavaScript não lê o cookie; a chave não vai para o storage).
  const [token, setToken] = useState('')
  const [authed, setAuthed] = useState(remembered)
  const [remember, setRemember] = useState(true)
  const [draft, setDraft] = useState('')
  const [error, setError] = useState<Error | null>(null)
  const [connecting, setConnecting] = useState(false)
  const loginController = useRef<AbortController | null>(null)
  useEffect(() => () => loginController.current?.abort(), [])
  useEffect(() => { if (!authed) document.title = 'Badoo — Conectar' }, [authed])

  async function connect(event: FormEvent) {
    event.preventDefault()
    if (connecting) return
    const controller = new AbortController()
    loginController.current = controller
    setConnecting(true); setError(null)
    try {
      const status = await request<{ configured: boolean; paused: boolean }>('status', draft.trim(), controller.signal)
      if (!status.configured) throw new ApiError('BADOO_NOT_CONFIGURED', 'A chave foi aceita. Configure BADOO_SESSION no servidor e reinicie o backend para conectar sua conta.')
      if (status.paused) throw new ApiError('BADOO_PAUSED', 'As chamadas da conta estão pausadas. Revise a sessão no servidor.')
      if (remember) await post('session', draft.trim(), {}, controller.signal)
      clearCache()
      setToken(draft.trim()); setDraft(''); setAuthed(true)
    } catch (reason) {
      if (!controller.signal.aborted) setError(reason instanceof Error ? reason : new Error('Não foi possível conectar.'))
    } finally { if (!controller.signal.aborted) setConnecting(false) }
  }

  async function disconnect() {
    // Esquece o navegador também; falha de rede não impede sair da tela.
    await del('session', token).catch(() => undefined)
    clearCache()
    setToken(''); setDraft(''); setError(null); setAuthed(false); onDisconnect()
  }

  if (authed) return <Workspace token={token} onDisconnect={disconnect} />
  return <div className="app-shell real-shell">
    <div className="mode-bar"><span>Badoo</span></div>
    <main className="real-connect">
      <div className="real-connect-icon"><Icon name="lock" size={35} /></div>
      <h1>Conecte sua conta</h1>
      <p>Entre para acessar seus encontros, curtidas e conversas.</p>
      <form onSubmit={connect}>
        <label htmlFor="operator-key">Chave de acesso ao servidor</label>
        <input id="operator-key" type="password" autoComplete="off" value={draft} required maxLength={512} onChange={event => setDraft(event.target.value)} aria-describedby="key-help" />
        <small id="key-help">Use a chave da nossa API. O cookie Badoo é configurado somente no servidor.</small>
        <label className="real-remember"><input type="checkbox" checked={remember} onChange={event => setRemember(event.target.checked)} /><span>Lembrar neste navegador por 30 dias</span></label>
        <button className="primary-button" disabled={connecting || !draft.trim()}>{connecting ? 'Conectando…' : 'Conectar'}</button>
      </form>
      {error && <ErrorNotice error={error} />}
    </main>
  </div>
}

function Workspace({ token, onDisconnect }: { token: string; onDisconnect: () => void }) {
  const [page, setPage] = useState<Page>('me')
  useEffect(() => { document.title = `Badoo — ${titleOf(page)}` }, [page])
  const [me, setMe] = useState<Person | null>(() => readCache<Person>('me'))
  const [people, setPeople] = useState<PeoplePage | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<Error | null>(null)
  const [selected, setSelected] = useState<Person | null>(null)
  const [chat, setChat] = useState<Person | null>(null)
  const [gallery, setGallery] = useState<{ photos: Photo[]; index: number } | null>(null)
  const [search, setSearch] = useState('')
  const [revision, setRevision] = useState(0)
  const [encounterIndex, setEncounterIndex] = useState(0)
  const [pagination, setPagination] = useState('')
  const [append, setAppend] = useState(false)
  const [more, setMore] = useState(false)
  const [busy, setBusy] = useState(false)
  const [showSearch, setShowSearch] = useState(false)
  const [notice, setNotice] = useState<{ kind: 'match' | 'info' | 'error'; text: string; person?: Person } | null>(null)
  const [profileLoading, setProfileLoading] = useState(false)
  const [likes, setLikes] = useState<LikesStatus | null>(null)
  const [drafts, setDrafts] = useState<Draft[] | null>(null)
  const [draftsRevision, setDraftsRevision] = useState(0)
  const content = useRef<HTMLElement>(null)
  const loadedRevision = useRef(revision)
  const contexts = useRef<Partial<Record<Page, DiscoveryContext>>>({})
  const activePage = useRef(page)
  const previousPage = useRef<Page>('nearby')
  activePage.current = page
  if (isDiscovery(page)) contexts.current[page] = {
    data: people, focusId: people?.items[encounterIndex]?.id ?? null, search, selected,
    scrollTop: contexts.current[page]?.scrollTop ?? 0,
  }
  // Acrescentar perfis ao fim da lista não anima o perfil que está sendo lido.
  useDataTransition(content, chat ? null : page === 'me' ? me : isDiscovery(page) ? people?.items[page === 'encounters' ? encounterIndex : 0] : people, page)

  useLayoutEffect(() => {
    content.current?.scrollTo(0, isDiscovery(page) ? contexts.current[page]?.scrollTop ?? 0 : 0)
  }, [page])

  useEffect(() => {
    if (isDiscovery(page) && people) {
      const context = contexts.current[page]!
      writeCache(`view:${page}`, { focusId: context.focusId, search: context.search, scrollTop: context.scrollTop })
    }
  }, [page, people, encounterIndex, search])

  useEffect(() => { if (people && page !== 'me' && !isTool(page)) writeCache(page, people) }, [people, page])

  // Rascunhos pendentes do agente: badge na navegação e cartão dentro da conversa.
  useEffect(() => {
    let stopped = false
    const load = () => request<Draft[]>('drafts', token).then(data => { if (!stopped) setDrafts(data) }).catch(() => { if (!stopped) setDrafts([]) })
    void load()
    const timer = window.setInterval(load, 15000)
    return () => { stopped = true; window.clearInterval(timer) }
  }, [token, draftsRevision])
  const reloadDrafts = () => setDraftsRevision(value => value + 1)

  function replacePerson(updated: Person) {
    markCacheStale('nearby', 'encounters', 'likes', 'connections')
    for (const resource of ['nearby', 'encounters', 'likes', 'connections'] as const) {
      const cached = readCache<PeoplePage>(resource) ?? contexts.current[resource]?.data
      if (cached) {
        const data = { ...cached, items: cached.items.map(p => p.id === updated.id ? { ...p, ...updated } : p) }
        writeCache(resource, data)
        const context = contexts.current[resource]
        if (context) contexts.current[resource] = { ...context, data, selected: context.selected?.id === updated.id ? updated : context.selected }
      }
    }
    setPeople(old => old && { ...old, items: old.items.map(p => p.id === updated.id ? { ...p, ...updated } : p) })
    setSelected(old => old?.id === updated.id ? { ...old, ...updated } : old)
    setChat(old => old?.id === updated.id ? { ...old, ...updated } : old)
  }

  async function vote(person: Person, like: boolean) {
    if (busy) return
    setBusy(true); setNotice(null)
    try {
      const result = await post<VoteResult>('encounters/vote', token, { person_id: person.id, vote: like ? 'like' : 'pass' })
      if (result.likes) setLikes(result.likes)
      if (result.result === 'match') setNotice({ kind: 'match', text: `Vocês deram match com ${person.name}!`, person })
      else if (result.result === 'quota_reached') setNotice({ kind: 'info', text: result.message || 'Suas curtidas acabaram por hoje.' })
      else if (result.result !== 'accepted') setNotice({ kind: 'info', text: result.message || 'O Badoo pediu uma ação antes de continuar.' })
      if (result.result === 'accepted' || result.result === 'match') {
        // Só anima a saída depois de o servidor confirmar o voto.
        // Sem votação otimista: falhas mantêm o card e os controles atuais.
        const card = content.current?.querySelector<HTMLElement>('.real-encounter')
        if (activePage.current === 'encounters' && card?.dataset.personId === person.id && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
          await card.animate([
            { opacity: 1, transform: 'translateX(0) rotate(0)' },
            { opacity: 0, transform: `translateX(${like ? 28 : -28}px) rotate(${like ? 1 : -1}deg)` },
          ], { duration: 160, easing: 'ease-in', fill: 'forwards' }).finished.catch(() => undefined)
        }
        markCacheStale('encounters', 'nearby', 'likes', 'connections', 'likes-quota')
        writeCache('dismissed:encounters', [...new Set([...(readCache<string[]>('dismissed:encounters') ?? []), person.id])].slice(-1000), 'encounters/vote')
        if (result.likes) writeCache('likes-quota', result.likes, 'likes-quota')
        const context = contexts.current.encounters
        const previous = readCache<PeoplePage>('encounters') ?? context?.data
        if (previous) {
          const updated = { ...previous, items: previous.items.filter(p => p.id !== person.id), likes_remaining: result.likes?.remaining ?? previous.likes_remaining }
          writeCache('encounters', updated)
          const oldIndex = Math.max(0, previous.items.findIndex(p => p.id === context?.focusId))
          const nextIndex = context?.focusId !== person.id ? updated.items.findIndex(p => p.id === context?.focusId) : Math.min(oldIndex, updated.items.length - 1)
          const index = Math.max(0, nextIndex)
          if (context) contexts.current.encounters = { ...context, data: updated, focusId: updated.items[index]?.id ?? null }
          if (activePage.current === 'encounters') {
            setPeople(updated); setEncounterIndex(index)
            if (context?.focusId === person.id) content.current?.scrollTo(0, 0)
          }
        }
      }
    } catch (reason) {
      setNotice({ kind: 'error', text: reason instanceof Error ? reason.message : 'Não foi possível votar.' })
    } finally { setBusy(false) }
  }

  async function toggleFavourite(person: Person) {
    if (busy) return
    setBusy(true); setNotice(null)
    const next = !person.favourite
    try {
      await post('favourites', token, { person_id: person.id, favourite: next })
      replacePerson({ ...person, favourite: next })
    } catch (reason) {
      setNotice({ kind: 'error', text: reason instanceof Error ? reason.message : 'Não foi possível atualizar os favoritos.' })
    } finally { setBusy(false) }
  }

  async function openFullProfile(person: Person) {
    if (profileLoading) return
    setProfileLoading(true); setNotice(null)
    try {
      const full = await request<Person>(`profile?person_id=${encodeURIComponent(person.id)}`, token)
      // A foto da folder 6 vem censurada; o perfil completo não muda isso.
      replacePerson({ ...full, blurred: person.blurred, liked_you: person.liked_you || full.liked_you })
    } catch (reason) {
      setNotice({ kind: 'error', text: reason instanceof Error ? reason.message : 'Não foi possível abrir o perfil.' })
    } finally { setProfileLoading(false) }
  }

  useEffect(() => {
    const controller = new AbortController()
    const force = loadedRevision.current !== revision
    loadedRevision.current = revision
    if (isTool(page)) { setLoading(false); setError(null); return }
    if (page === 'encounters') query<LikesStatus>('likes-quota', token, { force }).then(data => { if (!controller.signal.aborted) setLikes(data) }).catch(() => undefined)
    setLoading(true); setError(null)
    const path = page + (pagination ? `?${pagination}` : '')
    const promise = page === 'me'
      ? query<Person>(path, token, { force }).then(data => { if (!controller.signal.aborted) setMe(old => sameData(old, data) ? old : data) })
      : query<PeoplePage>(path, token, { cacheKey: page, force, merge: isDiscovery(page) ? (old, data) => mergeDiscovery(old ?? contexts.current[page]?.data ?? null, data, append, page === 'encounters' ? readCache<string[]>('dismissed:encounters') ?? [] : []) : append ? (old, data) => ({
        ...data, items: Array.from(new Map([...(old?.items ?? []), ...data.items].map(person => [person.id, person])).values()),
      }) : undefined }).then(data => {
        if (controller.signal.aborted) return
        setPeople(old => sameData(old, data) ? old : data)
      })
    promise.catch(reason => {
      if (reason instanceof DOMException && reason.name === 'AbortError') return
      if (!controller.signal.aborted) {
        if (reason instanceof ApiError && ['UNAUTHORIZED', 'BADOO_SESSION_EXPIRED'].includes(reason.code)) {
          clearCache(); setMe(null); setPeople(null)
        }
        setError(reason instanceof Error ? reason : new Error('Não foi possível consultar.'))
      }
    }).finally(() => { if (!controller.signal.aborted) { setLoading(false); setMore(false) } })
    return () => controller.abort()
  }, [page, token, revision, pagination, append])

  function navigate(next: Page) {
    if (next === page) return
    if (next === 'search') previousPage.current = page
    const currentView = contexts.current[page]
    if (isDiscovery(page) && currentView) writeCache(`view:${page}`, { focusId: currentView.focusId, search: currentView.search, scrollTop: currentView.scrollTop })
    const saved = isDiscovery(next) ? contexts.current[next] ?? readCache<DiscoveryView>(`view:${next}`) : null
    const data = next === 'me' || isTool(next) ? null : readCache<PeoplePage>(next) ?? contexts.current[next]?.data ?? null
    if (isDiscovery(next) && saved) contexts.current[next] = { ...saved, data, selected: contexts.current[next]?.selected ?? null }
    setPage(next); setPeople(data); setLoading(!isTool(next)); setError(null); setMore(false); setSelected(isDiscovery(next) ? contexts.current[next]?.selected ?? null : null); setChat(null); setGallery(null); setSearch(saved?.search ?? ''); setEncounterIndex(Math.max(0, data?.items.findIndex(p => p.id === saved?.focusId) ?? 0)); setPagination(''); setAppend(false); setNotice(null); setShowSearch(false)
  }
  function refresh() {
    reloadDrafts()
    setPagination(''); setAppend(false); setRevision(value => value + 1)
  }
  function loadMore() {
    if (!people || loading) return
    setMore(true); setAppend(true)
    setPagination(people.next_cursor ? `cursor=${encodeURIComponent(people.next_cursor)}` : `offset=${people.next_offset ?? 0}`)
  }
  const current = people?.items[encounterIndex]
  const visible = people?.items.filter(person => person.name.toLocaleLowerCase('pt-BR').includes(search.toLocaleLowerCase('pt-BR'))) ?? []
  const hasData = page === 'me' ? !!me : !!people
  const knownPhotos = page === 'likes' ? ['nearby', 'encounters', 'connections'].flatMap(key => readCache<PeoplePage>(key)?.items ?? []) : []

  return <div className={`app-shell real-shell ${page === 'encounters' ? 'real-encounters-shell' : ''}`}>
    <div className="mode-bar connected"><span><i />Conta conectada</span><AgentActivity token={token} onOpenAgent={() => { setChat(null); navigate('agent') }} onFinished={reloadDrafts} /><button onClick={onDisconnect}>Desconectar</button></div>
    <header className="topbar">{chat ? <><button className="icon-button" aria-label="Voltar às conexões" onClick={() => setChat(null)}><Icon name="back" /></button><button className="chat-heading" onClick={() => setSelected(chat)}><span className="avatar tiny"><Picture person={chat} /></span><strong>{chat.name}</strong></button></> : <>{page === 'search' && <button className="icon-button" aria-label="Voltar" onClick={() => navigate(previousPage.current)}><Icon name="back" /></button>}<h1>{titleOf(page)}</h1><div className="real-topbar-actions"><button className="icon-button" aria-label="Atualizar dados" aria-disabled={loading} onClick={() => { if (!loading) refresh() }}><Icon name="undo" size={22} /></button>{(page === 'nearby' || page === 'encounters' || page === 'likes') && <button className="icon-button" aria-label="Busca avançada" title="Busca avançada: bio, interesses, hashtags, regex" onClick={() => navigate('search')}><Icon name="search" size={22} /></button>}{page === 'encounters' && likes && <LikesMeter likes={likes} />}{(page === 'nearby' || page === 'encounters') && <button className="icon-button real-filter-button" aria-label="Filtros de busca" onClick={() => setShowSearch(true)}><Icon name="filter" size={22} /></button>}</div></>}</header>
    <main className={`page-content real-page real-page-${page}`} ref={content} aria-busy={loading} onScroll={event => {
      const context = contexts.current[page]
      if (isDiscovery(page) && context) context.scrollTop = event.currentTarget.scrollTop
    }}>
      {error && <ErrorNotice error={error} retry={error instanceof ApiError && ['UNAUTHORIZED', 'BADOO_SESSION_EXPIRED', 'BADOO_ACTION_REQUIRED', 'BADOO_SIGNATURE_REJECTED'].includes(error.code) ? undefined : () => setRevision(value => value + 1)} />}
      {notice && <div className={`real-notice real-notice-${notice.kind}`} role={notice.kind === 'error' ? 'alert' : 'status'}><Icon name={notice.kind === 'match' ? 'heart' : 'info'} size={21} /><p>{notice.text}</p>{notice.kind === 'match' && notice.person && <button className="outline-button" onClick={() => { const person = notice.person!; setNotice(null); navigate('connections'); setChat(person) }}>Conversar</button>}<button className="icon-button" aria-label="Fechar aviso" onClick={() => setNotice(null)}><Icon name="close" size={18} /></button></div>}
      {loading && !chat && (!hasData || more) && <LoadingState label={more ? 'Buscando mais perfis…' : 'Consultando sua conta…'} layout={hasData ? undefined : page === 'me' ? 'profile' : page === 'connections' ? 'list' : page === 'encounters' ? 'card' : 'grid'} />}
      {page === 'me' && me && <>
        <div className="own-profile real-own-profile">
          <div className="real-own-identity">
            <button className="own-photo-wrap" aria-label="Ampliar minha foto" disabled={!me.photos?.length} onClick={() => setGallery({ photos: me.photos, index: 0 })}><Picture person={me} /></button>
            <div className="real-own-summary"><Identity person={me} /></div>
          </div>
          <Details person={me} showIdentity={false} own />
        </div>
        <section className="real-own-photos"><h2>Minhas fotos <span>{me.photos?.length ?? 0}</span></h2>{me.photos?.length ? <div className="real-photo-grid">{me.photos.map((photo, index) => <button key={photo.id} aria-label={`Abrir minha foto ${index + 1}`} onClick={() => setGallery({ photos: me.photos, index })}><RemoteImage url={photo.url} label={`Minha foto ${index + 1}`} /></button>)}</div> : <p>Nenhuma foto foi retornada para este perfil.</p>}</section>
        <section className="real-own-tools" aria-label="Recursos da conta">
          <div className="real-own-note"><Icon name="lock" size={20} /><p>A edição do perfil ainda não está disponível por aqui. Você pode gerenciar o agente na aba Agente.</p></div>
          <div className="real-own-links">
            <button className="outline-button" onClick={() => navigate('agent')}>Configurar o agente<Icon name="chevron" size={16} /></button>
            <a className="outline-button" href="/api/docs" target="_blank" rel="noreferrer">Documentação da API<Icon name="chevron" size={16} /></a>
          </div>
        </section>
      </>}
      {page === 'connections' && chat && <Conversation key={chat.id} person={chat} token={token} agentDraft={drafts?.find(d => d.person_id === chat.id) ?? null} onDraftDone={reloadDrafts} />}
      {page === 'agent' && <AgentPage token={token} pending={drafts} onDecided={reloadDrafts} revision={revision} />}
      {page === 'autolike' && <AutolikePage token={token} revision={revision} onOpenSearch={() => navigate('search')} />}
      {page === 'search' && <SearchPage token={token} revision={revision} />}
      {page === 'connections' && !chat && hasData && <>
        <label className="chat-search"><Icon name="search" size={19} /><input placeholder="Buscar uma conexão" aria-label="Buscar uma conexão" value={search} onChange={event => setSearch(event.target.value)} /></label>
        <div className="connections-section-heading"><h2>Conversas recentes</h2><span>{visible.length}{people?.has_more ? '+' : ''}</span></div>
        <div className="conversation-list">{visible.map(person => <button className={`conversation-row ${person.unread ? 'unread' : ''}`} key={person.id} onClick={() => { setChat(person); content.current?.scrollTo(0, 0) }}><span className="avatar medium"><Picture person={person} /></span><span className="conversation-text"><strong>{person.name}{drafts?.some(d => d.person_id === person.id) && <em className="agent-row-tag">rascunho</em>}</strong><span>{person.last_message || person.status || 'Conexão na sua conta'}</span></span>{person.unread && <span className="real-unread" aria-label="Atividade não lida" />}</button>)}</div>
        {!visible.length && <p className="real-empty">{search ? 'Nenhuma conexão com esse nome.' : 'Nenhuma conexão nesta página.'}</p>}
      </>}
      {page === 'nearby' && hasData && <>
        <div className="people-grid">{visible.map(person => <button className="person-card" key={person.id} title={[person.city, person.distance, person.verified ? 'Perfil verificado' : null].filter(Boolean).join(' · ')} onClick={() => setSelected(person)} aria-label={`Ver dados de ${person.name}`}><Picture person={person} /><span className="person-card-info"><strong><span className="person-name">{person.name}</span>{person.age != null && <span>, {person.age}</span>}{person.online && <i className="status-dot" title="Online agora" />}</strong><span className="person-card-meta">{[person.distance, person.city].filter(Boolean)[0] || (person.interests[0] ?? '')}</span></span></button>)}</div>
        {!visible.length && <p className="real-empty">Nenhuma pessoa nesta página.</p>}
        <details className="real-feed-info"><summary><Icon name="info" size={14} />Sobre esta lista</summary><p>Pessoas por perto, pela localização da sua conta. Os filtros de busca são compartilhados com Encontros.</p></details>
      </>}
      {page === 'encounters' && hasData && <>
        {current ? <ProfileCard key={current.id} person={current} className="encounter-card real-encounter" onPhoto={current.photos.length ? () => setGallery({ photos: current.photos, index: 0 }) : undefined} onDetails={() => setSelected(current)} /> : <p className="real-empty">Nenhum perfil na fila. Atualize para buscar mais.</p>}
        <p className="real-list-note">Curtir e passar são enviados ao Badoo. Você também pode pular sem votar.</p>
      </>}
      {page === 'likes' && hasData && <>
        <p className="real-likes-intro">Veja quem curtiu você.</p>
        <div className="people-grid real-likes-grid">{visible.map(item => {
          const person = preferAvailablePhoto(item, knownPhotos)
          const location = likesLocation(person)
          return <button className="person-card real-like-card" key={person.id} onClick={() => setSelected(person)} aria-label={`Ver dados de ${person.name}`} title={[person.name, person.age, location].filter(value => value != null && value !== '').join(' · ')}>
            <span className="person-card-media"><Picture person={person} /></span>
            <span className="person-card-info"><strong><span className="person-name">{person.name}</span>{person.age != null && <span className="person-age">, {person.age}</span>}{person.verified && <Icon name="verified" size={14} />}</strong><span className="person-card-location">{location || 'Curtiu você'}</span></span>
          </button>
        })}</div>
        {!visible.length && <p className="real-empty">Ninguém nesta página.</p>}
      </>}
      {!chat && people?.has_more && (people.next_cursor || people.next_offset != null) && <button className="outline-button real-more" aria-disabled={loading} onClick={loadMore}>Carregar mais</button>}
    </main>
    {page === 'encounters' && hasData && current && <div className="real-encounter-controls" role="group" aria-label="Ações do encontro" aria-busy={busy}>
      <div className="real-encounter-action-row">
        <button className="encounter-step" aria-label="Anterior" title="Perfil anterior" disabled={!encounterIndex || busy} onClick={() => setEncounterIndex(value => value - 1)}><Icon name="back" size={18} /></button>
        <button className="real-vote real-vote-pass" aria-label="Passar" disabled={busy} onClick={() => vote(current, false)}><Icon name="dismiss" size={22} /><span>Passar</span></button>
        <button className="real-vote real-vote-like" aria-label="Curtir" disabled={busy || !!likes?.reached} onClick={() => vote(current, true)}><Icon name="heart" size={22} filled /><span>Curtir</span></button>
        <button className="encounter-step" aria-label="Pular sem votar" title="Pular sem votar" disabled={busy || encounterIndex >= (people?.items.length ?? 0) - 1} onClick={() => { setEncounterIndex(value => value + 1); content.current?.scrollTo(0, 0) }}><Icon name="chevron" size={18} /></button>
      </div>
      <span className="real-encounter-position" aria-label={`Perfil ${encounterIndex + 1} de ${people?.items.length}`}>{encounterIndex + 1} de {people?.items.length}</span>
    </div>}
    <nav className="bottom-nav" aria-label="Navegação da conta">{navigation.map(item => <button className={page === item.page ? 'active' : ''} key={item.page} aria-label={item.title} aria-describedby={item.page === 'agent' && drafts?.length ? 'agent-pending-description' : undefined} onClick={() => navigate(item.page)} aria-current={page === item.page ? 'page' : undefined}><span className="nav-icon"><Icon name={item.icon} size={25} />{item.page === 'agent' && !!drafts?.length && <><span className="notification-dot" aria-hidden="true" /><span className="sr-only" id="agent-pending-description">{drafts.length} rascunho(s) pendente(s)</span></>}</span><span>{item.title}</span></button>)}</nav><div className="safe-area" />
    {selected && <Modal title={selected.name} onClose={() => setSelected(null)} className="real-person-modal"><ProfileCard person={selected} className="real-selected" onPhoto={selected.photos.length ? () => setGallery({ photos: selected.photos, index: 0 }) : undefined}><div className="real-profile-actions">
      <button className="outline-button" disabled={profileLoading} onClick={() => openFullProfile(selected)}>{profileLoading ? 'Carregando…' : 'Ver perfil completo'}</button>
      {page !== 'likes' && <button className="outline-button" aria-pressed={!!selected.favourite} disabled={busy} onClick={() => toggleFavourite(selected)}><Icon name="star" size={17} filled={!!selected.favourite} />{selected.favourite ? 'Favorito' : 'Favoritar'}</button>}
      {page === 'connections' && <button className="primary-button" onClick={() => { setChat(selected); setSelected(null) }}>Conversar</button>}
    </div>
    {selected.photos.length > 1 && <div className="real-photo-grid">{selected.photos.map((photo, index) => <button key={photo.id} aria-label={`Abrir foto ${index + 1} de ${selected.name}`} onClick={() => setGallery({ photos: selected.photos, index })}><RemoteImage url={photo.url} label={`Foto ${index + 1} de ${selected.name}`} /></button>)}</div>}
    <p className="real-list-note">“Ver perfil completo” consulta o perfil no Badoo; não foi possível confirmar se isso registra visita.</p></ProfileCard></Modal>}
    {gallery && <PhotoGallery photos={gallery.photos} initial={gallery.index} onClose={() => setGallery(null)} />}
    {showSearch && <SearchSettingsModal token={token} onClose={() => setShowSearch(false)} onApplied={() => {
      invalidateCache('nearby', 'encounters', 'view:nearby', 'view:encounters')
      delete contexts.current.nearby; delete contexts.current.encounters
      setPeople(null); setSelected(null); setEncounterIndex(0); setSearch(''); content.current?.scrollTo(0, 0); refresh()
    }} />}
  </div>
}
