import { useEffect, useRef, useState, type FormEvent } from 'react'
import { Icon, type IconName } from '../components/Icon'
import { Modal } from '../components/Modal'
import { ApiError, post, request, type PeoplePage, type Person, type Photo, type VoteResult } from './api'
import { PhotoGallery, RemoteImage } from './PhotoGallery'
import { Conversation } from './Conversation'
import { SearchSettingsModal } from './SearchSettings'

type Page = 'nearby' | 'encounters' | 'likes' | 'connections' | 'me'
const navigation: { page: Page; title: string; icon: IconName }[] = [
  { page: 'nearby', title: 'Por perto', icon: 'nearby' },
  { page: 'encounters', title: 'Encontros', icon: 'cards' },
  { page: 'likes', title: 'Curtidas', icon: 'heart' },
  { page: 'connections', title: 'Conexões', icon: 'chat' },
  { page: 'me', title: 'Perfil', icon: 'person' },
]

function Picture({ person, className = '' }: { person: Person; className?: string }) {
  return <RemoteImage url={person.image_url} label={`Foto de ${person.name}`} className={className} />
}

function Details({ person }: { person: Person }) {
  return <div className="real-details">
    <h2>{person.name}{person.age != null && `, ${person.age}`}{person.verified && <span className="verified" title="Foto verificada"><Icon name="check" size={12} /></span>}</h2>
    {(person.city || person.distance) && <p className="real-location"><Icon name="nearby" size={17} />{[person.city, person.distance].filter(Boolean).join(' · ')}</p>}
    {person.status && <p className="real-muted">{person.status}</p>}
    {person.intention && <section><h3>Por aqui para</h3><p>{person.intention}</p></section>}
    {person.about && <section><h3>Sobre mim</h3><p className="real-about">{person.about}</p></section>}
    {person.interests.length > 0 && <section><h3>Interesses</h3><div className="chips interests">{person.interests.map((interest, i) => <span key={`${interest}-${i}`}>{interest}</span>)}</div></section>}
    {person.languages.length > 0 && <section><h3>Idiomas</h3><div className="chips interests">{person.languages.map((lang, i) => <span key={`${lang}-${i}`}>{lang}</span>)}</div></section>}
    {person.details.length > 0 && <section><h3>Detalhes</h3><dl className="real-detail-list">{person.details.map((detail, i) => <div key={`${detail.name}-${i}`}><dt>{detail.name}</dt><dd>{detail.value}</dd></div>)}</dl></section>}
  </div>
}

function ErrorNotice({ error, retry }: { error: Error; retry?: () => void }) {
  return <div className="real-error" role="alert"><Icon name="info" size={23} /><p>{error.message}</p>{retry && <button className="outline-button" onClick={retry}>Tentar novamente</button>}</div>
}

export function ConnectedApp({ onDisconnect }: { onDisconnect: () => void }) {
  // A chave do nosso servidor permanece somente na memória deste componente.
  const [token, setToken] = useState('')
  const [draft, setDraft] = useState('')
  const [error, setError] = useState<Error | null>(null)
  const [connecting, setConnecting] = useState(false)
  const loginController = useRef<AbortController | null>(null)
  useEffect(() => () => loginController.current?.abort(), [])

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
      setToken(draft.trim()); setDraft('')
    } catch (reason) {
      if (!controller.signal.aborted) setError(reason instanceof Error ? reason : new Error('Não foi possível conectar.'))
    } finally { if (!controller.signal.aborted) setConnecting(false) }
  }

  if (token) return <Workspace token={token} onDisconnect={() => { setToken(''); onDisconnect() }} />
  return <div className="app-shell real-shell">
    <div className="mode-bar"><span>Conectar sua conta</span><button onClick={onDisconnect}>Voltar à demonstração</button></div>
    <main className="real-connect">
      <div className="real-connect-icon"><Icon name="lock" size={35} /></div>
      <h1>Sua conta, por aqui.</h1>
      <p>Converse, vote e acompanhe sua conta na interface que você já conhece.</p>
      <form onSubmit={connect}>
        <label htmlFor="operator-key">Chave de acesso ao servidor</label>
        <input id="operator-key" type="password" autoComplete="off" value={draft} required maxLength={512} onChange={event => setDraft(event.target.value)} aria-describedby="key-help" />
        <small id="key-help">Use a chave da nossa API. O cookie Badoo é configurado somente no servidor.</small>
        <button className="primary-button" disabled={connecting || !draft.trim()}>{connecting ? 'Conectando…' : 'Conectar'}</button>
      </form>
      {error && <ErrorNotice error={error} />}
      <div className="real-consultation"><Icon name="eye" size={19} /><p>Converse com suas conexões, vote nos encontros, veja quem curtiu você e favorite perfis. As ações são enviadas de verdade ao Badoo.</p></div>
    </main>
  </div>
}

function Workspace({ token, onDisconnect }: { token: string; onDisconnect: () => void }) {
  const [page, setPage] = useState<Page>('me')
  const [me, setMe] = useState<Person | null>(null)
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
  const content = useRef<HTMLElement>(null)

  function replacePerson(updated: Person) {
    setPeople(old => old && { ...old, items: old.items.map(p => p.id === updated.id ? { ...p, ...updated } : p) })
    setSelected(old => old?.id === updated.id ? { ...old, ...updated } : old)
    setChat(old => old?.id === updated.id ? { ...old, ...updated } : old)
  }

  async function vote(person: Person, like: boolean) {
    if (busy) return
    setBusy(true); setNotice(null)
    try {
      const result = await post<VoteResult>('encounters/vote', token, { person_id: person.id, vote: like ? 'like' : 'pass' })
      if (result.result === 'match') setNotice({ kind: 'match', text: `Vocês deram match com ${person.name}!`, person })
      else if (result.result === 'quota_reached') setNotice({ kind: 'info', text: result.message || 'Suas curtidas acabaram por hoje.' })
      else if (result.result !== 'accepted') setNotice({ kind: 'info', text: result.message || 'O Badoo pediu uma ação antes de continuar.' })
      if (result.result === 'accepted' || result.result === 'match') {
        setPeople(old => old && { ...old, items: old.items.filter(p => p.id !== person.id), likes_remaining: like && old.likes_remaining != null ? Math.max(0, old.likes_remaining - 1) : old.likes_remaining })
        setEncounterIndex(index => Math.max(0, Math.min(index, (people?.items.length ?? 1) - 2)))
        content.current?.scrollTo(0, 0)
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
    setLoading(true); setError(null)
    const path = page + (pagination ? `?${pagination}` : '')
    const promise = page === 'me'
      ? request<Person>(path, token, controller.signal).then(data => { if (!controller.signal.aborted) setMe(data) })
      : request<PeoplePage>(path, token, controller.signal).then(data => setPeople(old => {
        if (controller.signal.aborted) return old
        if (!append || !old) return data
        const items = Array.from(new Map([...old.items, ...data.items].map(person => [person.id, person])).values())
        return { ...data, items }
      }))
    promise.catch(reason => {
      if (!controller.signal.aborted) setError(reason instanceof Error ? reason : new Error('Não foi possível consultar.'))
    }).finally(() => { if (!controller.signal.aborted) { setLoading(false); setMore(false) } })
    return () => controller.abort()
  }, [page, token, revision, pagination, append])

  function navigate(next: Page) {
    if (next === page) return
    setPage(next); setPeople(null); setSelected(null); setChat(null); setGallery(null); setSearch(''); setEncounterIndex(0); setPagination(''); setAppend(false); setNotice(null); setShowSearch(false)
    content.current?.scrollTo(0, 0)
  }
  function refresh() {
    setPeople(null); setMe(null); setPagination(''); setAppend(false); setEncounterIndex(0); setRevision(value => value + 1)
  }
  function loadMore() {
    if (!people || loading) return
    setMore(true); setAppend(true)
    setPagination(people.next_cursor ? `cursor=${encodeURIComponent(people.next_cursor)}` : `offset=${people.next_offset ?? 0}`)
  }
  const current = people?.items[encounterIndex]
  const visible = people?.items.filter(person => person.name.toLocaleLowerCase('pt-BR').includes(search.toLocaleLowerCase('pt-BR'))) ?? []
  const hasData = page === 'me' ? !!me : !!people

  return <div className="app-shell real-shell">
    <div className="mode-bar connected"><span><i />Conta conectada</span><button onClick={onDisconnect}>Desconectar</button></div>
    <header className="topbar">{chat ? <><button className="icon-button" aria-label="Voltar às conexões" onClick={() => setChat(null)}><Icon name="back" /></button><button className="chat-heading" onClick={() => setSelected(chat)}><span className="avatar tiny"><Picture person={chat} /></span><strong>{chat.name}</strong></button></> : <><h1>{navigation.find(item => item.page === page)?.title}</h1><div className="real-topbar-actions">{(page === 'nearby' || page === 'encounters') && <button className="icon-button real-filter-button" aria-label="Filtros de busca" onClick={() => setShowSearch(true)}><Icon name="filter" size={22} /></button>}<button className="icon-button" aria-label="Atualizar dados" disabled={loading} onClick={refresh}><Icon name="undo" size={22} /></button></div></>}</header>
    <main className={`page-content real-page real-page-${page}`} ref={content} aria-busy={loading}>
      {error && <ErrorNotice error={error} retry={error instanceof ApiError && ['UNAUTHORIZED', 'BADOO_SESSION_EXPIRED', 'BADOO_ACTION_REQUIRED', 'BADOO_SIGNATURE_REJECTED'].includes(error.code) ? undefined : () => setRevision(value => value + 1)} />}
      {notice && <div className={`real-notice real-notice-${notice.kind}`} role={notice.kind === 'error' ? 'alert' : 'status'}><Icon name={notice.kind === 'match' ? 'heart' : 'info'} size={21} /><p>{notice.text}</p>{notice.kind === 'match' && notice.person && <button className="outline-button" onClick={() => { const person = notice.person!; setNotice(null); navigate('connections'); setChat(person) }}>Conversar</button>}<button className="icon-button" aria-label="Fechar aviso" onClick={() => setNotice(null)}><Icon name="close" size={18} /></button></div>}
      {loading && <div className="real-loading" role="status"><span className="real-spinner" />{more ? 'Buscando mais perfis…' : 'Consultando sua conta…'}</div>}
      {!error && page === 'me' && me && <>
        <div className="own-profile real-own-profile"><button className="own-photo-wrap" aria-label="Ampliar minha foto" disabled={!me.photos?.length} onClick={() => setGallery({ photos: me.photos, index: 0 })}><Picture person={me} /></button><Details person={me} /></div>
        <section className="real-own-photos"><h2>Minhas fotos <span>{me.photos?.length ?? 0}</span></h2>{me.photos?.length ? <div className="real-photo-grid">{me.photos.map((photo, index) => <button key={photo.id} aria-label={`Abrir minha foto ${index + 1}`} onClick={() => setGallery({ photos: me.photos, index })}><RemoteImage url={photo.url} label={`Minha foto ${index + 1}`} /></button>)}</div> : <p>Nenhuma foto foi retornada para este perfil.</p>}</section>
        <div className="real-consultation"><Icon name="lock" size={21} /><p>Edição de perfil e configurações ainda não estão disponíveis por aqui.</p></div>
        <a className="outline-button real-docs-link" href="/api/docs" target="_blank" rel="noreferrer">Documentação da API<Icon name="chevron" size={17} /></a>
      </>}
      {page === 'connections' && chat && <Conversation key={chat.id} person={chat} token={token} />}
      {page === 'connections' && !chat && hasData && <>
        <label className="chat-search"><Icon name="search" size={19} /><input placeholder="Buscar uma conexão" aria-label="Buscar uma conexão" value={search} onChange={event => setSearch(event.target.value)} /></label>
        <p className="real-list-note">Abra uma conexão para ler e responder. Mensagens enviadas chegam de verdade à outra pessoa.</p>
        <div className="conversation-list">{visible.map(person => <button className={`conversation-row ${person.unread ? 'unread' : ''}`} key={person.id} onClick={() => { setChat(person); content.current?.scrollTo(0, 0) }}><span className="avatar medium"><Picture person={person} /></span><span className="conversation-text"><strong>{person.name}</strong><span>{person.last_message || person.status || 'Conexão na sua conta'}</span></span>{person.unread && <span className="real-unread" aria-label="Atividade não lida" />}</button>)}</div>
        {!visible.length && <p className="real-empty">{search ? 'Nenhuma conexão com esse nome.' : 'Nenhuma conexão nesta página.'}</p>}
      </>}
      {page === 'nearby' && hasData && <>
        <p className="real-list-note">Pessoas por perto, pela localização do seu aparelho. Use o funil para filtrar no servidor por gênero, idade e localização (os mesmos dos Encontros). Filtros de estilo de vida são do Badoo Premium.</p>
        <div className="people-grid">{visible.map(person => <button className="person-card" key={person.id} onClick={() => setSelected(person)} aria-label={`Ver dados de ${person.name}`}><Picture person={person} />{person.online && <span className="real-online-dot" title="Online agora" />}<span className="person-card-shadow" /><span className="person-card-info"><strong>{person.name}{person.age != null && `, ${person.age}`}</strong><span>{[person.distance, person.city].filter(Boolean)[0] || (person.interests[0] ?? '')}</span></span></button>)}</div>
        {!visible.length && <p className="real-empty">Nenhuma pessoa nesta página.</p>}
      </>}
      {page === 'encounters' && hasData && <>
        <p className="real-list-note">Curtir e passar são enviados ao Badoo. Curtir notifica a pessoa e pode gerar match.{people?.likes_remaining != null && <> Curtidas restantes: <strong>{people.likes_remaining}</strong>.</>} Use o funil para filtrar no servidor por gênero, idade e localização (demais filtros são do Badoo Premium).</p>
        {current ? <article className="encounter-card real-encounter" key={current.id}><button className="real-encounter-photo" aria-label={`Ver fotos de ${current.name}`} disabled={!current.photos.length} onClick={() => setGallery({ photos: current.photos, index: 0 })}><Picture person={current} /></button><Details person={current} /><div className="real-vote-actions"><button className="real-vote real-vote-pass" aria-label="Passar" disabled={busy} onClick={() => vote(current, false)}><Icon name="close" size={28} /></button><span>{encounterIndex + 1} / {people?.items.length}</span><button className="real-vote real-vote-like" aria-label="Curtir" disabled={busy} onClick={() => vote(current, true)}><Icon name="heart" size={28} filled /></button></div><div className="real-encounter-actions"><button className="outline-button" disabled={!encounterIndex} onClick={() => setEncounterIndex(value => value - 1)}>Anterior</button><button className="outline-button" disabled={encounterIndex >= (people?.items.length ?? 0) - 1} onClick={() => { setEncounterIndex(value => value + 1); content.current?.scrollTo(0, 0) }}>Pular sem votar</button></div></article> : <p className="real-empty">Nenhum perfil na fila. Atualize para buscar mais.</p>}
      </>}
      {page === 'likes' && hasData && <>
        <p className="real-list-note">Pessoas que curtiram você. Sem premium, o Badoo envia as fotos censuradas e oculta a idade; o primeiro nome e o texto do perfil costumam vir.</p>
        <div className="people-grid">{visible.map(person => <button className={`person-card ${person.blurred ? 'real-blurred' : ''}`} key={person.id} onClick={() => setSelected(person)} aria-label={`Ver dados de ${person.name}`}><Picture person={person} /><span className="person-card-shadow" /><span className="person-card-info"><strong>{person.name}{person.age != null && `, ${person.age}`}</strong><span>{person.details[0] ? `${person.details[0].name}: ${person.details[0].value}` : 'Curtiu você'}</span></span></button>)}</div>
        {!visible.length && <p className="real-empty">Ninguém nesta página.</p>}
      </>}
      {!chat && people?.has_more && (people.next_cursor || people.next_offset != null) && <button className="outline-button real-more" disabled={loading} onClick={loadMore}>Carregar mais</button>}
    </main>
    <nav className="bottom-nav" aria-label="Navegação da conta">{navigation.map(item => <button className={page === item.page ? 'active' : ''} key={item.page} onClick={() => navigate(item.page)} aria-current={page === item.page ? 'page' : undefined}><span className="nav-icon"><Icon name={item.icon} size={25} /></span><span>{item.title}</span></button>)}</nav><div className="safe-area" />
    {selected && <Modal title={selected.name} onClose={() => setSelected(null)}><div className="real-selected"><Picture person={selected} /><Details person={selected} /><div className="real-profile-actions">
      <button className="outline-button" disabled={profileLoading} onClick={() => openFullProfile(selected)}>{profileLoading ? 'Carregando…' : 'Ver perfil completo'}</button>
      {page !== 'likes' && <button className="outline-button" aria-pressed={!!selected.favourite} disabled={busy} onClick={() => toggleFavourite(selected)}><Icon name="star" size={17} filled={!!selected.favourite} />{selected.favourite ? 'Favorito' : 'Favoritar'}</button>}
      {page === 'connections' && <button className="primary-button" onClick={() => { setChat(selected); setSelected(null) }}>Conversar</button>}
    </div>
    {selected.photos.length > 1 && <div className="real-photo-grid">{selected.photos.map((photo, index) => <button key={photo.id} aria-label={`Abrir foto ${index + 1} de ${selected.name}`} onClick={() => setGallery({ photos: selected.photos, index })}><RemoteImage url={photo.url} label={`Foto ${index + 1} de ${selected.name}`} /></button>)}</div>}
    <p className="real-list-note">“Ver perfil completo” consulta o perfil no Badoo; não foi possível confirmar se isso registra visita.</p></div></Modal>}
    {gallery && <PhotoGallery photos={gallery.photos} initial={gallery.index} onClose={() => setGallery(null)} />}
    {showSearch && <SearchSettingsModal token={token} onClose={() => setShowSearch(false)} onApplied={refresh} />}
  </div>
}
