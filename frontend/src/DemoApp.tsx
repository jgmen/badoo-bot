import { useEffect, useRef, useState, type FormEvent, type ReactNode } from 'react'
import { Icon, type IconName } from './components/Icon'
import { Modal } from './components/Modal'
import { profiles, initialConversations, defaultFilters, type Profile, type Filters, type Conversation } from './data/demo'

type Page = 'encounters' | 'people-nearby' | 'likes' | 'connections' | 'profile' | 'settings'
type Vote = 'like' | 'pass' | 'crush'
type Popup = 'filters' | 'premium' | 'extra' | 'edit' | 'options' | null
const titles: Record<Page, string> = { encounters: 'Encontros', 'people-nearby': 'Por perto', likes: 'Curtidas', connections: 'Conversas', profile: 'Perfil', settings: 'Configurações' }
const tabs: { page: Page; label: string; icon: IconName }[] = [
  { page: 'people-nearby', label: 'Por perto', icon: 'nearby' }, { page: 'encounters', label: 'Encontros', icon: 'cards' },
  { page: 'likes', label: 'Curtidas', icon: 'heart' }, { page: 'connections', label: 'Conversas', icon: 'chat' }, { page: 'profile', label: 'Perfil', icon: 'person' },
]

function currentPage(): Page {
  const path = location.pathname.split('/').filter(Boolean)[0]
  if (path === 'own-profile') return 'profile'
  return path && path in titles ? path as Page : 'encounters'
}
function useStored<T,>(key: string, initial: T) {
  const [value, setValue] = useState<T>(() => { try { return JSON.parse(localStorage.getItem(`badoo-demo:${key}`) ?? 'null') ?? initial } catch { return initial } })
  useEffect(() => { try { localStorage.setItem(`badoo-demo:${key}`, JSON.stringify(value)) } catch { /* A prévia também funciona sem armazenamento. */ } }, [key, value])
  return [value, setValue] as const
}
function Badge() { return <span className="verified" title="Perfil verificado"><Icon name="check" size={11} /><span className="sr-only">Perfil verificado</span></span> }
function Avatar({ profile, size = '', onClick }: { profile: Profile; size?: string; onClick?: () => void }) {
  const contents = <><img src={profile.image} alt={profile.name} />{profile.online && <span className="online-dot" />}</>
  return onClick ? <button className={`avatar ${size}`} onClick={onClick} aria-label={`Ver perfil de ${profile.name}`}>{contents}</button> : <span className={`avatar ${size}`}>{contents}</span>
}
function Empty({ icon = 'heart', title, children, action, label }: { icon?: IconName; title: string; children: ReactNode; action: () => void; label: string }) {
  return <div className="empty-state"><div className="empty-icon"><Icon name={icon} size={42} /></div><h2>{title}</h2><p>{children}</p><button className="primary-button" onClick={action}>{label}</button></div>
}

export default function DemoApp({ onConnect }: { onConnect: () => void }) {
  const [page, setPage] = useState<Page>(currentPage)
  const [popup, setPopup] = useState<Popup>(null)
  const [filters, setFilters] = useStored<Filters>('filters', defaultFilters)
  const [draft, setDraft] = useState(filters)
  const [votes, setVotes] = useStored<Record<string, Vote>>('votes', {})
  const [history, setHistory] = useState<string[]>([])
  const [conversations, setConversations] = useStored<Conversation[]>('conversations', initialConversations)
  const [chatId, setChatId] = useState<string | null>(null)
  const [chatFilter, setChatFilter] = useState('Todas')
  const [search, setSearch] = useState('')
  const [message, setMessage] = useState('')
  const [profile, setProfile] = useState<Profile | null>(null)
  const [photoIndex, setPhotoIndex] = useState(0)
  const [gallery, setGallery] = useState<Profile | null>(null)
  const [toast, setToast] = useState('')
  const [match, setMatch] = useState<Profile | null>(null)
  const [likeTab, setLikeTab] = useState('Gostaram de você')
  const [profileTab, setProfileTab] = useState('Planos')
  const [own, setOwn] = useStored('own', { name: 'Alex', age: 27, about: 'Um café, uma boa conversa e um novo lugar para conhecer. Por aqui para encontrar conexões de verdade.', city: 'São Paulo', intention: 'Aberto a conversar' })
  const [ownDraft, setOwnDraft] = useState(own)
  const [settings, setSettings] = useStored('settings', { notifications: true, sound: false, online: true })
  const scroller = useRef<HTMLDivElement>(null)
  const chatEnd = useRef<HTMLDivElement>(null)
  const activeConversation = conversations.find(c => c.profileId === chatId)
  const chatProfile = profiles.find(p => p.id === chatId)
  const unread = conversations.reduce((sum, c) => sum + c.unread, 0)
  const available = profiles.filter(p => p.age >= filters.minAge && p.age <= filters.maxAge && p.distance <= filters.distance && (!filters.onlineOnly || p.online) && (!filters.verifiedOnly || p.verified))
  const encounter = available.find(p => !votes[p.id])
  const liked = profiles.filter(p => votes[p.id] === 'like' || votes[p.id] === 'crush')
  const incoming = profiles.filter(p => p.id === 'camila' || p.id === 'laura' || p.id === 'isabela')
  const activeFilters = Object.keys(defaultFilters).some(key => filters[key as keyof Filters] !== defaultFilters[key as keyof Filters])

  function navigate(next: Page, push = true) {
    setPage(next); setChatId(null); setProfile(null); setPhotoIndex(0); setSearch(''); setPopup(null)
    if (push) window.history.pushState({}, '', `/${next === 'profile' ? 'own-profile' : next}`)
    scroller.current?.scrollTo(0, 0)
  }
  useEffect(() => { const pop = () => navigate(currentPage(), false); window.addEventListener('popstate', pop); return () => window.removeEventListener('popstate', pop) }, [])
  useEffect(() => { document.title = `Badoo — ${titles[page]}` }, [page])
  useEffect(() => { if (!toast) return; const timer = setTimeout(() => setToast(''), 3500); return () => clearTimeout(timer) }, [toast])
  useEffect(() => { chatEnd.current?.scrollIntoView({ block: 'end', behavior: 'smooth' }) }, [chatId, activeConversation?.messages.length])
  useEffect(() => { setPhotoIndex(0); scroller.current?.scrollTo(0, 0) }, [encounter?.id])

  function openFilters() { setDraft(filters); setPopup('filters') }
  function vote(person: Profile, value: Vote) {
    setVotes(old => ({ ...old, [person.id]: value })); setHistory(old => [...old, person.id]); setProfile(null)
    if (value === 'pass') return
    if (!conversations.some(c => c.profileId === person.id) && (person.id === 'ana' || person.id === 'isabela')) {
      setConversations(old => [...old, { profileId: person.id, unread: 0, messages: [] }]); setMatch(person)
    } else setToast(value === 'crush' ? `Crush de demonstração enviado para ${person.name}` : `Você curtiu ${person.name}`)
  }
  function undo() {
    const last = history[history.length - 1]
    if (!last) { setToast('Você ainda não passou por nenhum perfil.'); return }
    setVotes(old => { const next = { ...old }; delete next[last]; return next }); setHistory(old => old.slice(0, -1)); setToast('Último perfil recuperado')
  }
  function openChat(id: string) {
    setMatch(null); setProfile(null); setPage('connections'); setChatId(id)
    if (location.pathname !== '/connections') window.history.pushState({}, '', '/connections')
    setConversations(old => old.some(c => c.profileId === id) ? old.map(c => c.profileId === id ? { ...c, unread: 0 } : c) : [...old, { profileId: id, unread: 0, messages: [] }])
  }
  function sendMessage(event: FormEvent) {
    event.preventDefault()
    if (!message.trim() || !chatId) return
    const newMessage = { id: crypto.randomUUID(), text: message.trim(), own: true, time: new Intl.DateTimeFormat('pt-BR', { hour: '2-digit', minute: '2-digit' }).format(new Date()) }
    setConversations(old => old.map(c => c.profileId === chatId ? { ...c, messages: [...c.messages, newMessage] } : c)); setMessage('')
  }
  function profileDetails(person: Profile) {
    return <div className="profile-details">
      <section><h3>Por que {person.name} está aqui</h3><div className="intention-box"><Icon name="chat" filled size={30} /><strong>{person.intention}</strong></div></section>
      <section><h3>Sobre mim</h3><p>{person.about}</p></section>
      <section><h3>Informações de {person.name}</h3><div className="chips"><span>☀️ {person.age} anos</span><span>💬 Português</span><span>📍 A {person.distance} km</span><span>✨ Espontânea</span><span>🎓 Ensino superior</span></div></section>
      <section className="prompt-card"><span>O encontro perfeito começa com…</span><p>Uma boa conversa e vontade de se conhecer de verdade.</p></section>
      <section><h3>Trabalho</h3><p>{person.job}</p></section>
      <section><h3>Interesses</h3><div className="chips interests">{person.interests.map(item => <span key={item}>{item}</span>)}</div></section>
      <section><h3>Localização atual</h3><p className="with-icon"><Icon name="nearby" size={19} />{person.city}, Brasil · A {person.distance} km</p><div className="map-placeholder" aria-hidden="true"><span /><span /><span /><Icon name="nearby" filled size={36} /></div></section>
      <section><h3>Verificação</h3><p className="with-icon">{person.verified ? <><Badge />{person.name} tem foto verificada</> : <><Icon name="camera" size={20} />Perfil ainda não verificado</>}</p></section>
    </div>
  }
  function grid(items: Profile[], locked = false) {
    return <div className="people-grid">{items.map(person => <button className={`person-card ${locked ? 'locked' : ''}`} key={person.id} onClick={() => locked ? setPopup('premium') : setProfile(person)} aria-label={locked ? 'Descobrir quem curtiu você' : `Ver perfil de ${person.name}`}>
      <img src={person.image} alt={locked ? '' : person.name} loading="lazy" />
      {locked ? <span className="lock-bubble"><Icon name="heart" filled size={24} /></span> : <><span className="person-card-shadow" /><span className="person-card-info"><strong>{person.name}, {person.age}{person.verified && <Badge />}</strong><span>{person.online ? <><i className="status-dot" /> Online agora</> : `A ${person.distance} km de você`}</span></span></>}
    </button>)}</div>
  }

  return <>
    <div className="app-shell">
      <div className="mode-bar"><span>Demonstração · dados fictícios</span><button onClick={onConnect}>Conectar conta</button></div>
      <header className="topbar">
        {page === 'connections' && chatId && chatProfile ? <><button className="icon-button" aria-label="Voltar às conversas" onClick={() => setChatId(null)}><Icon name="back" /></button><button className="chat-heading" onClick={() => setProfile(chatProfile)}><Avatar profile={chatProfile} /><span><strong>{chatProfile.name}{chatProfile.verified && <Badge />}</strong><small>{chatProfile.online ? 'Online agora' : 'Conexão recente'}</small></span></button><button className="icon-button" aria-label="Informações do perfil" onClick={() => setProfile(chatProfile)}><Icon name="info" /></button></> : <>
          {page === 'settings' && <button className="icon-button" aria-label="Voltar ao perfil" onClick={() => navigate('profile')}><Icon name="back" /></button>}
          <h1>{titles[page]}</h1>
          {(page === 'encounters' || page === 'people-nearby') && <>{page === 'encounters' && <button className="icon-button undo-button" title="Desfazer" aria-label="Desfazer última ação" onClick={undo}><Icon name="undo" size={21} /></button>}<button className={`icon-button ${activeFilters ? 'filters-active' : ''}`} aria-label="Filtrar pessoas" onClick={openFilters}><Icon name="filter" size={28} /></button></>}
          {page === 'connections' && <button className="icon-button" aria-label="Buscar conversas" onClick={() => document.querySelector<HTMLInputElement>('.chat-search input')?.focus()}><Icon name="search" /></button>}
          {page === 'profile' && <><button className="icon-button" aria-label="Configurações" onClick={() => navigate('settings')}><Icon name="settings" /></button><button className="icon-button" aria-label="Editar perfil" onClick={() => { setOwnDraft(own); setPopup('edit') }}><Icon name="edit" /></button></>}
        </>}
      </header>

      <main className={`page-content page-${page} ${chatId && page === 'connections' ? 'chat-open' : ''}`} ref={scroller}>
        {page === 'encounters' && (encounter ? <article className="encounter-card" key={encounter.id}>
          <div className="encounter-photo">
            <button className="photo-open" onClick={() => { setGallery(encounter); setPhotoIndex(0) }} aria-label={`Ampliar foto de ${encounter.name}`}><img src={encounter.image} alt={`Foto de demonstração de ${encounter.name}`} /></button>
            <div className="photo-top-shadow" /><div className="encounter-person"><h2>{encounter.verified && <Badge />}{encounter.name}, {encounter.age}{encounter.online && <i className="status-dot" />}</h2>{encounter.isNew && <span className="new-pill"><Icon name="leaf" size={16} />Chegou agora</span>}</div>
            <button className="photo-options icon-button" aria-label="Opções do perfil" onClick={() => setPopup('options')}><Icon name="more" size={29} /></button>
            <button className="photo-info" aria-label={`Conhecer ${encounter.name}`} onClick={() => scroller.current?.scrollTo({ top: Math.max(0, (scroller.current.querySelector('.profile-details') as HTMLElement)?.offsetTop - 75), behavior: 'smooth' })}><Icon name="info" size={22} /></button>
          </div>
          {profileDetails(encounter)}
        </article> : <Empty icon="cards" title={available.length ? 'Você está em dia!' : 'Vamos ampliar os horizontes?'} label={available.length ? 'Ver perfis novamente' : 'Ajustar filtros'} action={() => available.length ? (setVotes({}), setHistory([])) : openFilters()}>{available.length ? 'Você já viu todos os perfis desta demonstração. Que tal dar mais uma olhada?' : 'Nenhum perfil corresponde a esses filtros. Tente aumentar a distância ou a faixa de idade.'}</Empty>)}

        {page === 'people-nearby' && <><div className="nearby-intro"><span className="with-icon"><Icon name="nearby" size={17} />São Paulo, Brasil</span><span>{available.length} pessoas por perto</span></div>{available.length ? grid(available) : <Empty icon="nearby" title="Ninguém por aqui ainda" label="Ajustar filtros" action={openFilters}>Amplie a distância ou mude os filtros para encontrar mais pessoas.</Empty>}<p className="list-footer">Uma conexão pode estar mais perto do que você imagina.</p></>}

        {page === 'likes' && <><div className="segment-tabs"><button className={likeTab === 'Gostaram de você' ? 'selected' : ''} onClick={() => setLikeTab('Gostaram de você')}>Gostaram de você <span>{incoming.length}</span></button><button className={likeTab === 'Você curtiu' ? 'selected' : ''} onClick={() => setLikeTab('Você curtiu')}>Você curtiu {liked.length > 0 && <span>{liked.length}</span>}</button></div>{likeTab === 'Gostaram de você' ? <><div className="likes-intro"><div className="heart-bloom"><Icon name="heart" filled size={35} /></div><h2>Alguém quer conhecer você</h2><p>Descubra quem já curtiu seu perfil.<br />O primeiro passo pode ser seu.</p><button className="primary-button" onClick={() => setPopup('premium')}>Ver quem gostou de você</button></div>{grid(incoming, true)}<p className="demo-note">Curtidas ilustrativas desta demonstração.</p></> : liked.length ? grid(liked) : <div className="empty-state likes-empty"><div className="avatar-stack"><img src="/images/julia.jpg" alt="" /><img src="/images/avatar.jpg" alt="" /><img src="/images/ana.jpg" alt="" /><span><Icon name="heart" filled size={19} /></span></div><h2>Uma curtida pode mudar tudo</h2><p>Os perfis que você curtir nos Encontros aparecem aqui. Encontre alguém que tenha a ver com você.</p><button className="primary-button" onClick={() => navigate('encounters')}>Ir para Encontros</button></div>}</>}

        {page === 'connections' && (chatId && chatProfile && activeConversation ? <>
          <div className="chat-messages"><div className="chat-date">Sua conversa com {chatProfile.name}</div><div className="chat-safety"><Icon name="lock" size={14} />Conversa de demonstração, salva apenas neste navegador.</div>
            {activeConversation.messages.length === 0 && <div className="new-match"><Avatar profile={chatProfile} size="large" /><h2>Vocês deram match!</h2><p>Uma boa conversa começa com um “oi”.</p><button className="outline-button" onClick={() => setMessage(`Oi, ${chatProfile.name}! Tudo bem? 😊`)}>Dizer oi 👋</button></div>}
            {activeConversation.messages.map(msg => <div className={`message-row ${msg.own ? 'own' : ''}`} key={msg.id}>{!msg.own && <Avatar profile={chatProfile} size="tiny" />}<div className="message-bubble"><p>{msg.text}</p><small>{msg.time}{msg.own && <Icon name="check" size={13} />}</small></div></div>)}<div ref={chatEnd} />
          </div>
          <form className="message-composer" onSubmit={sendMessage}><button type="button" className="icon-button" aria-label="Adicionar emoji" onClick={() => setMessage(old => old + ' 😊')}><Icon name="smile" size={25} /></button><input aria-label="Mensagem" placeholder="Escreva uma mensagem…" value={message} onChange={e => setMessage(e.target.value)} maxLength={2000} /><button type="submit" className="send-button" disabled={!message.trim()} aria-label="Enviar mensagem"><Icon name="send" size={23} /></button></form>
        </> : <>
          <section className="matches-section"><h2>Novas conexões <span>{conversations.length}</span></h2><div className="matches-row"><button className="new-like-circle" onClick={() => navigate('likes')} aria-label="Ver suas curtidas"><span><Icon name="heart" filled size={28} /></span><small>Curtidas</small></button>{conversations.map(c => { const person = profiles.find(item => item.id === c.profileId)!; return <div className="match-item" key={person.id}><Avatar profile={person} onClick={() => openChat(person.id)} /><small>{person.name}</small></div> })}</div></section>
          <div className="conversations-heading"><h2>Mensagens</h2><select aria-label="Filtrar conversas" value={chatFilter} onChange={e => setChatFilter(e.target.value)}><option>Todas</option><option>Não lidas</option><option>Online</option></select></div>
          <label className="chat-search"><Icon name="search" size={19} /><input placeholder="Buscar uma conversa" aria-label="Buscar uma conversa" value={search} onChange={e => setSearch(e.target.value)} /></label>
          <div className="conversation-list">{conversations.filter(c => { const person = profiles.find(item => item.id === c.profileId)!; return person.name.toLocaleLowerCase('pt-BR').includes(search.toLocaleLowerCase('pt-BR')) && (chatFilter !== 'Não lidas' || c.unread > 0) && (chatFilter !== 'Online' || person.online) }).map(c => { const person = profiles.find(item => item.id === c.profileId)!; const last = c.messages[c.messages.length - 1]; return <button className={`conversation-row ${c.unread ? 'unread' : ''}`} key={person.id} onClick={() => openChat(person.id)}><Avatar profile={person} size="medium" /><span className="conversation-text"><strong>{person.name}{person.verified && <Badge />}</strong><span>{last ? `${last.own ? 'Você: ' : ''}${last.text}` : 'Vocês deram match! Diga oi 👋'}</span></span><span className="conversation-meta"><small>{last?.time ?? 'Agora'}</small>{c.unread > 0 && <b>{c.unread}</b>}</span></button> })}</div>
          {conversations.filter(c => { const person = profiles.find(item => item.id === c.profileId)!; return person.name.toLocaleLowerCase('pt-BR').includes(search.toLocaleLowerCase('pt-BR')) && (chatFilter !== 'Não lidas' || c.unread > 0) && (chatFilter !== 'Online' || person.online) }).length === 0 && <div className="no-conversations"><Icon name="chat" size={36} /><p>Nenhuma conversa encontrada.</p><button className="text-button" onClick={() => { setSearch(''); setChatFilter('Todas') }}>Ver todas as conversas</button></div>}
        </>)}

        {page === 'profile' && <>
          <div className="own-profile"><button className="own-photo-wrap" aria-label="Editar meu perfil" onClick={() => { setOwnDraft(own); setPopup('edit') }}><img src="/images/avatar.jpg" alt="Avatar fictício do perfil" /><span className="completion-badge">75%</span></button><div className="own-profile-summary"><h2>{own.name}, {own.age}</h2><button className="own-intention" onClick={() => { setOwnDraft(own); setPopup('edit') }}><Icon name="chat" filled size={17} />{own.intention}</button><small>{own.city}, Brasil</small></div></div>
          <button className="profile-question" onClick={() => { setOwnDraft(own); setPopup('edit') }}><span><Icon name="person" filled size={18} /></span>Conte um pouco mais sobre você<Icon name="chevron" size={20} /></button>
          <div className="segment-tabs profile-tabs">{['Planos', 'Segurança'].map(tab => <button className={profileTab === tab ? 'selected' : ''} key={tab} onClick={() => setProfileTab(tab)}>{tab}</button>)}</div>
          {profileTab === 'Planos' ? <div className="profile-plan-area"><div className="plan-summary"><button onClick={() => setPopup('premium')}><Icon name="gauge" size={33} /><small>Atividade</small><span className="activity-level">Baixa</span></button><button onClick={() => setPopup('premium')}><span className="credit-symbol">0<span>+</span></span><small>Créditos</small><span>Adicionar</span></button></div>
            <div className="plan-carousel" aria-label="Planos de demonstração">{[{name:'Extra',className:'extra-plan',features:['Mais perfis nos Encontros','Créditos extras','Menos anúncios']},{name:'Premium',className:'premium-plan',features:['Veja quem gostou de você','Tenha uma segunda chance','Destaque suas conversas']}].map(plan => <article className={`plan-card ${plan.className}`} key={plan.name}><h3><b>badoo</b> {plan.name}</h3><button className="plan-cta" onClick={() => setPopup(plan.name === 'Extra' ? 'extra' : 'premium')}>Conhecer {plan.name}</button><div className="plan-comparison"><div className="plan-table-head"><span /><span>Grátis</span><strong>{plan.name}</strong></div>{plan.features.map(feature => <div className="plan-feature" key={feature}><span>{feature}</span><Icon name="close" size={17} /><Icon name="check" size={18} /></div>)}<button className="plan-all-features" onClick={() => setPopup(plan.name === 'Extra' ? 'extra' : 'premium')}>Ver todos os recursos</button></div></article>)}</div><p className="demo-note">Planos ilustrativos. Nenhuma cobrança é realizada.</p></div> : <div className="profile-safety"><div className="safety-intro"><Icon name="verified" size={40} /><h2>Conheça pessoas com mais tranquilidade</h2><p>Você decide o que compartilhar e como se conectar.</p></div><button className="safety-link" onClick={() => navigate('settings')}><Icon name="eye" size={24} /><span><strong>Privacidade do perfil</strong><small>Gerencie seu status e suas preferências</small></span><Icon name="chevron" size={18} /></button><button className="safety-link" onClick={() => { setOwnDraft(own); setPopup('edit') }}><Icon name="person" size={24} /><span><strong>Suas informações</strong><small>Revise os dados do seu perfil</small></span><Icon name="chevron" size={18} /></button><p className="demo-note">Prévia independente. Todos os perfis são fictícios.<br />Suas alterações ficam apenas neste navegador.</p></div>}
        </>}

        {page === 'settings' && <div className="settings-page"><section><h2>Preferências</h2>{([{ key: 'notifications', title: 'Notificações', description: 'Mostrar novidades sobre suas conexões', icon: 'bell' }, { key: 'sound', title: 'Sons do aplicativo', description: 'Sons ao receber mensagens', icon: 'music' }, { key: 'online', title: 'Status online', description: 'Mostrar quando você estiver online', icon: 'eye' }] as const).map(item => <label className="setting-row" key={item.key}><Icon name={item.icon} size={22} /><span><strong>{item.title}</strong><small>{item.description}</small></span><input type="checkbox" role="switch" checked={settings[item.key]} onChange={e => setSettings(old => ({ ...old, [item.key]: e.target.checked }))} /><span className="toggle" /></label>)}</section><section><h2>Conta</h2><button className="setting-link" onClick={() => { setOwnDraft(own); setPopup('edit') }}><Icon name="person" size={22} />Editar informações do perfil<Icon name="chevron" size={19} /></button><div className="setting-link"><Icon name="globe" size={22} />Idioma<span>Português (Brasil)</span></div></section><section className="about-demo"><Icon name="info" size={27} /><h2>Sobre esta demonstração</h2><p>Recriação visual independente do Badoo em React. Os perfis, matches e mensagens são fictícios. Nenhuma ação é enviada ao Badoo e não há compras reais.</p><button className="outline-button" onClick={() => { setVotes({}); setHistory([]); setConversations(initialConversations); setFilters(defaultFilters); setOwn({ name: 'Alex', age: 27, about: 'Um café, uma boa conversa e um novo lugar para conhecer. Por aqui para encontrar conexões de verdade.', city: 'São Paulo', intention: 'Aberto a conversar' }); setSettings({ notifications: true, sound: false, online: true }); setToast('Demonstração restaurada') }}>Restaurar demonstração</button></section></div>}
      </main>
      {page === 'encounters' && encounter && <div className="vote-bar"><button className="vote-button vote-pass" aria-label="Não tenho interesse" title="Não tenho interesse" onClick={() => vote(encounter, 'pass')}><Icon name="close" size={38} /></button><button className="vote-button vote-crush" aria-label="Enviar um crush" title="Enviar um crush" onClick={() => vote(encounter, 'crush')}><Icon name="heart" filled size={28} /><span className="crush-spark">✦</span></button><button className="vote-button vote-like" aria-label="Curtir" title="Curtir" onClick={() => vote(encounter, 'like')}><Icon name="heart" filled size={33} /></button></div>}

      <nav className="bottom-nav" aria-label="Navegação principal">{tabs.map(tab => <button key={tab.page} onClick={() => navigate(tab.page)} className={page === tab.page || (page === 'settings' && tab.page === 'profile') ? 'active' : ''} aria-current={page === tab.page || (page === 'settings' && tab.page === 'profile') ? 'page' : undefined}><span className="nav-icon"><Icon name={tab.icon} size={25} filled={tab.icon === 'heart' || tab.icon === 'person' || tab.icon === 'nearby'} />{tab.page === 'connections' && unread > 0 && <i className="notification-dot"><span className="sr-only">{unread} não lidas</span></i>}</span><span>{tab.label}</span></button>)}</nav><div className="safe-area" />
    </div>

    {toast && <div className="toast" role="status"><Icon name="check" size={18} />{toast}<button className="icon-button" aria-label="Fechar aviso" onClick={() => setToast('')}><Icon name="close" size={16} /></button></div>}
    {popup === 'filters' && <Modal title="Quem você quer conhecer?" onClose={() => setPopup(null)}><form onSubmit={e => { e.preventDefault(); setFilters(draft); setPopup(null); setToast('Preferências atualizadas') }} className="filters-form"><div className="filter-description">Encontre pessoas que combinam com você.</div><fieldset><legend>Idade</legend><div className="age-inputs"><label>De<input type="number" min={18} max={draft.maxAge} value={draft.minAge} onChange={e => setDraft(old => ({ ...old, minAge: Math.max(18, Math.min(old.maxAge, Number(e.target.value))) }))} required /></label><span>até</span><label>Até<input type="number" min={draft.minAge} max={80} value={draft.maxAge} onChange={e => setDraft(old => ({ ...old, maxAge: Math.max(old.minAge, Math.min(80, Number(e.target.value))) }))} required /></label></div></fieldset><fieldset><legend>Distância <span>Até {draft.distance} km</span></legend><input className="range-input" type="range" min={1} max={100} value={draft.distance} aria-label="Distância máxima em quilômetros" onChange={e => setDraft(old => ({ ...old, distance: Number(e.target.value) }))} /><div className="range-labels"><span>1 km</span><span>100 km</span></div></fieldset><label className="filter-toggle"><span><strong>Online agora</strong><small>Pessoas que estão por aqui</small></span><input type="checkbox" role="switch" checked={draft.onlineOnly} onChange={e => setDraft(old => ({ ...old, onlineOnly: e.target.checked }))} /><span className="toggle" /></label><label className="filter-toggle"><span><strong>Perfis verificados</strong><small>Um pouco mais de tranquilidade</small></span><input type="checkbox" role="switch" checked={draft.verifiedOnly} onChange={e => setDraft(old => ({ ...old, verifiedOnly: e.target.checked }))} /><span className="toggle" /></label><button className="primary-button" type="submit">Aplicar filtros</button><button className="text-button reset-filters" type="button" onClick={() => setDraft(defaultFilters)}>Restaurar preferências</button></form></Modal>}
    {(popup === 'premium' || popup === 'extra') && <Modal title={`Badoo ${popup === 'extra' ? 'Extra' : 'Premium'}`} onClose={() => setPopup(null)} className="premium-modal"><div className="premium-symbol"><Icon name="crown" size={48} /></div><h3>Mais chances de dar certo.</h3><p>Conheça as possibilidades do {popup === 'extra' ? 'Extra' : 'Premium'}.</p><ul><li><Icon name="heart" size={21} /><span>{popup === 'extra' ? 'Veja mais perfis nos Encontros' : 'Descubra quem já curtiu você'}</span></li><li><Icon name="undo" size={21} /><span>{popup === 'extra' ? 'Conheça as opções de créditos' : 'Tenha uma segunda chance'}</span></li><li><Icon name="star" size={21} /><span>{popup === 'extra' ? 'Uma experiência com menos anúncios' : 'Destaque suas conversas'}</span></li></ul><div className="premium-demo-note"><Icon name="info" size={18} /><span>Esta é uma demonstração. Não há cobrança ou assinatura.</span></div><button className="primary-button" onClick={() => { setPopup(null); setToast('Prévia de plano — nenhuma compra realizada') }}>Entendi</button></Modal>}
    {popup === 'edit' && <Modal title="Editar perfil" onClose={() => setPopup(null)}><form className="edit-form" onSubmit={e => { e.preventDefault(); setOwn({ ...ownDraft, name: ownDraft.name.trim(), city: ownDraft.city.trim(), about: ownDraft.about.trim() }); setPopup(null); setToast('Perfil salvo neste navegador') }}><label>Nome<input value={ownDraft.name} onChange={e => setOwnDraft(old => ({ ...old, name: e.target.value }))} required maxLength={30} pattern=".*\S.*" /></label><label>Idade<input type="number" min={18} max={99} required value={ownDraft.age} onChange={e => setOwnDraft(old => ({ ...old, age: Number(e.target.value) }))} /></label><label>Cidade<input value={ownDraft.city} onChange={e => setOwnDraft(old => ({ ...old, city: e.target.value }))} required maxLength={60} pattern=".*\S.*" /></label><label>Por que estou aqui<select value={ownDraft.intention} onChange={e => setOwnDraft(old => ({ ...old, intention: e.target.value }))}><option>Aberto a conversar</option><option>Um relacionamento</option><option>Conhecer gente nova</option></select></label><label>Sobre mim<textarea rows={4} maxLength={500} value={ownDraft.about} onChange={e => setOwnDraft(old => ({ ...old, about: e.target.value }))} /><small>{ownDraft.about.length}/500</small></label><button className="primary-button" type="submit">Salvar alterações</button></form></Modal>}
    {popup === 'options' && <Modal title="Opções do perfil" onClose={() => setPopup(null)}><div className="options-list"><button onClick={() => { if (encounter) setProfile(encounter); setPopup(null) }}><Icon name="person" />Ver perfil completo<Icon name="chevron" size={18} /></button><button onClick={() => { setPopup(null); undo() }}><Icon name="undo" />Voltar ao último perfil<Icon name="chevron" size={18} /></button></div></Modal>}
    {profile && <Modal title={`${profile.name}, ${profile.age}`} onClose={() => setProfile(null)} className="person-modal"><div className="modal-portrait"><img src={profile.image} alt={`Foto fictícia de ${profile.name}`} />{profile.verified && <span className="verified-label"><Badge />Foto verificada</span>}</div>{profileDetails(profile)}<div className="profile-modal-actions"><button className="outline-button" onClick={() => { setProfile(null); setGallery(profile); setPhotoIndex(0) }}><Icon name="camera" size={18} />Ver foto</button><button className="primary-button" onClick={() => conversations.some(c => c.profileId === profile.id) ? openChat(profile.id) : vote(profile, 'like')}><Icon name={conversations.some(c => c.profileId === profile.id) ? 'chat' : 'heart'} filled size={20} />{conversations.some(c => c.profileId === profile.id) ? 'Conversar' : 'Curtir'}</button></div></Modal>}
    {gallery && <Modal title={`Foto de ${gallery.name}`} onClose={() => setGallery(null)} className="gallery-modal"><img className={`gallery-image crop-${photoIndex}`} src={gallery.image} alt={`Foto de banco de imagens para o perfil fictício de ${gallery.name}`} /><div className="gallery-controls"><button className="icon-button" aria-label="Enquadramento anterior" onClick={() => setPhotoIndex((photoIndex + 2) % 3)}><Icon name="back" /></button><span>Enquadramento {photoIndex + 1} de 3</span><button className="icon-button" aria-label="Próximo enquadramento" onClick={() => setPhotoIndex((photoIndex + 1) % 3)}><Icon name="chevron" /></button></div></Modal>}
    {match && <Modal title="É um match!" onClose={() => setMatch(null)} className="match-modal"><div className="match-confetti" aria-hidden="true">✦<span>✧</span>✦<span>✧</span></div><div className="matched-avatars"><img src="/images/avatar.jpg" alt="Seu avatar de demonstração" /><img src={match.image} alt={match.name} /><span><Icon name="heart" filled size={24} /></span></div><h3>O interesse é mútuo!</h3><p>Você e {match.name} curtiram um ao outro.<br />Que tal começar uma conversa?</p><button className="primary-button" onClick={() => openChat(match.id)}>Enviar uma mensagem<Icon name="chat" size={20} /></button><button className="text-button" onClick={() => setMatch(null)}>Continuar nos Encontros</button><small className="demo-note">Match simulado, sem interação com contas reais.</small></Modal>}
  </>
}
