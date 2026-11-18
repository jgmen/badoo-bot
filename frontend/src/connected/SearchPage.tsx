// Busca avançada no índice local de perfis (backend/.../profile_index.py).
import { useEffect, useRef, useState, type ReactNode } from 'react'
import { Icon } from '../components/Icon'
import { LoadingState } from '../components/LoadingState'
import { Modal } from '../components/Modal'
import { ApiError, del, post, put, request, type Person, type VoteResult } from './api'
import { RemoteImage } from './PhotoGallery'
import { ProfileCard } from './ProfileCard'
import { readCache, writeCache } from './cache'
import { ago } from './agent'
import type { AutolikeConfig } from './AutolikePage'

export type TextField = 'about' | 'interests' | 'intention' | 'name'
export interface TextRule {
  terms: string[]; mode: 'text' | 'wildcard' | 'regex'; match: 'any' | 'all'
  fields: TextField[]; exclude: string[]; contact: boolean; hashtags: string[]
}
type Source = 'nearby' | 'encounters' | 'liked_you'
interface Hit { field: string; text: string; start: number; end: number }
interface SearchItem {
  id: string; name: string; age: number | null; city: string | null; image_url: string | null; photos: string[]
  verified: boolean | null; about: string | null; interests: string[]; intention: string | null
  distance: string | null; distance_km: number | null; liked_you: boolean; blurred: boolean
  sources: Source[]; first_seen: number; last_seen: number
  hits: Hit[]; votable: boolean; openable: boolean
}
interface SearchPage { items: SearchItem[]; total: number; scanned: number; next_offset: number | null }
interface ScanState { state: 'idle' | 'running' | 'done' | 'failed' | 'cancelled'; pages?: number; done_pages?: number; profiles?: number; new?: number; error?: string | null; finished_at?: number | null }
interface IndexStats { total: number; by_source: Partial<Record<Source, number>>; oldest: number | null; with_about: number; retention_days: number; scan: ScanState }
interface Form {
  terms: string; exclude: string; hashtags: string
  mode: TextRule['mode']; match: TextRule['match']; fields: TextField[]; contact: boolean
  sources: Source[]; age_min: string; age_max: string; verified_only: boolean; sort: 'recent' | 'distance' | 'age'
}

export const FIELD_LABEL: Record<TextField, string> = { about: 'Bio', interests: 'Interesses', intention: 'Intenção', name: 'Nome' }
const SOURCE_LABEL: Record<Source, string> = { nearby: 'Por perto', encounters: 'Encontros', liked_you: 'Curtiu você' }
const MODES: { id: TextRule['mode']; label: string; hint: string }[] = [
  { id: 'text', label: 'Texto', hint: 'Acha o trecho em qualquer lugar: “arte” também acha “parte”.' },
  { id: 'wildcard', label: 'Curinga', hint: 'Palavra inteira; * = qualquer coisa, ? = uma letra. “arte” só a palavra; “*arte*” em qualquer lugar; “arte*” começa com.' },
  { id: 'regex', label: 'Regex', hint: 'Expressão regular (Python). Sem quantificadores aninhados como (a+)+ nem backreferences.' },
]
const EMPTY: Form = { terms: '', exclude: '', hashtags: '', mode: 'text', match: 'any', fields: ['about', 'interests', 'intention'], contact: false, sources: [], age_min: '', age_max: '', verified_only: false, sort: 'recent' }
const PRESETS: { label: string; apply: Partial<Form> }[] = [
  { label: 'Contato externo (Instagram, zap…)', apply: { contact: true } },
]

const lines = (value: string) => value.split('\n').map(v => v.trim()).filter(Boolean)
const tags = (value: string) => value.split(/[\s,]+/).map(v => v.replace(/^#/, '').trim()).filter(Boolean)
export function ruleOf(form: Pick<Form, 'terms' | 'exclude' | 'hashtags' | 'mode' | 'match' | 'fields' | 'contact'>): TextRule {
  return { terms: lines(form.terms), exclude: lines(form.exclude), hashtags: tags(form.hashtags), mode: form.mode, match: form.match, fields: form.fields, contact: form.contact }
}

/** Resumo legível de uma regra (também usado no painel do autolike). */
export function describeRule(rule: TextRule) {
  const parts: string[] = []
  if (rule.terms.length) parts.push(`${rule.match === 'all' ? 'todos de' : 'algum de'} ${rule.terms.map(t => `“${t}”`).join(', ')} (${MODES.find(m => m.id === rule.mode)?.label.toLowerCase()})`)
  if (rule.hashtags.length) parts.push(rule.hashtags.map(t => `#${t}`).join(' ou '))
  if (rule.contact) parts.push('com contato externo')
  if (rule.exclude.length) parts.push(`sem ${rule.exclude.map(t => `“${t}”`).join(', ')}`)
  return `${parts.join(' · ') || 'qualquer texto'} — em ${rule.fields.map(f => FIELD_LABEL[f].toLowerCase()).join(', ')}`
}

function Highlight({ hit }: { hit: Hit }) {
  return <p className="search-hit"><em>{FIELD_LABEL[hit.field as TextField] ?? hit.field}</em>{hit.text.slice(0, hit.start)}<mark>{hit.text.slice(hit.start, hit.end)}</mark>{hit.text.slice(hit.end)}</p>
}

function asPerson(item: SearchItem): Person {
  return {
    id: item.id, name: item.name, age: item.age, city: item.city, image_url: item.image_url, verified: item.verified,
    status: null, about: item.about, intention: item.intention, distance: item.distance, distance_km: item.distance_km,
    online: false, languages: [], interests: item.interests, unread: false, last_message: null,
    photos: item.photos.map((url, index) => ({ id: `${item.id}-${index}`, url })), details: [], favourite: null, match: null,
    liked_you: item.liked_you, blurred: item.blurred,
  }
}

function Toggle({ on, onClick, children }: { on: boolean; onClick: () => void; children: ReactNode }) {
  return <button type="button" className={on ? 'on' : ''} aria-pressed={on} onClick={onClick}>{children}</button>
}

export function SearchPage({ token, revision }: { token: string; revision: number }) {
  const [form, setFormState] = useState<Form>(() => ({ ...EMPTY, ...readCache<Partial<Form>>('search:form') }))
  const [page, setPage] = useState<SearchPage | null>(null)
  const [error, setError] = useState<Error | null>(null)
  const [stats, setStats] = useState<IndexStats | null>(null)
  const [hashtags, setHashtags] = useState<{ tag: string; count: number }[]>([])
  const [selected, setSelected] = useState<SearchItem | null>(null)
  const [full, setFull] = useState<Person | null>(null)
  const [busy, setBusy] = useState(false)
  const [notice, setNotice] = useState<{ kind: 'ok' | 'error'; text: string } | null>(null)
  const [scanPages, setScanPages] = useState(3)
  const [loadingMore, setLoadingMore] = useState(false)
  const [expanded, setExpanded] = useState(() => !!readCache<Partial<Form>>('search:form'))
  const requestId = useRef(0)

  const setForm = (update: Partial<Form>) => setFormState(old => { const next = { ...old, ...update }; writeCache('search:form', next); return next })
  const body = (offset: number) => ({
    rule: ruleOf(form), sources: form.sources, verified_only: form.verified_only, sort: form.sort, limit: 30, offset,
    age_min: form.age_min ? Number(form.age_min) : null, age_max: form.age_max ? Number(form.age_max) : null,
  })

  // Busca local (não chama o Badoo): roda a cada mudança, com debounce.
  useEffect(() => {
    const id = ++requestId.current
    const timer = window.setTimeout(() => {
      post<SearchPage>('search', token, body(0)).then(data => { if (id === requestId.current) { setPage(data); setError(null) } })
        .catch(reason => { if (id === requestId.current) setError(reason instanceof Error ? reason : new Error('Não foi possível buscar.')) })
    }, 300)
    return () => window.clearTimeout(timer)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token, revision, form, stats?.total])

  useEffect(() => {
    let stopped = false
    const load = () => {
      request<IndexStats>('search/index', token).then(data => { if (!stopped) setStats(old => JSON.stringify(old) === JSON.stringify(data) ? old : data) }).catch(() => undefined)
      request<{ tag: string; count: number }[]>('search/hashtags?limit=24', token).then(data => { if (!stopped) setHashtags(data) }).catch(() => undefined)
    }
    load()
    const timer = window.setInterval(load, stats?.scan.state === 'running' ? 4000 : 20000)
    return () => { stopped = true; window.clearInterval(timer) }
  }, [token, revision, stats?.scan.state])

  async function more() {
    if (!page?.next_offset || loadingMore) return
    setLoadingMore(true)
    try {
      const data = await post<SearchPage>('search', token, body(page.next_offset))
      setPage({ ...data, items: [...page.items, ...data.items] })
    } catch (reason) { setError(reason instanceof Error ? reason : new Error('Não foi possível buscar.')) }
    finally { setLoadingMore(false) }
  }

  async function act(action: () => Promise<string>) {
    if (busy) return
    setBusy(true); setNotice(null)
    try { setNotice({ kind: 'ok', text: await action() }) }
    catch (reason) { setNotice({ kind: 'error', text: reason instanceof Error ? reason.message : 'Não foi possível concluir.' }) }
    finally { setBusy(false) }
  }

  const scan = () => act(async () => {
    const state = await post<ScanState>('search/scan', token, { pages: scanPages })
    setStats(old => old && { ...old, scan: state })
    return `Varredura iniciada: até ${scanPages} página(s) do Por perto, com pausas.`
  })
  const clear = () => {
    if (!window.confirm('Apagar todos os perfis do índice local? Eles voltam conforme as listas forem carregadas.')) return
    void act(async () => { setStats(await del<IndexStats>('search/index', token)); return 'Índice apagado.' })
  }
  const useInAutolike = () => act(async () => {
    const current = await request<{ config: AutolikeConfig }>('autolike', token)
    await put('autolike', token, { ...current.config, text_rule: ruleOf(form) })
    return 'Regra salva no autolike: ele só curte perfis que passam nela (quem já curtiu você continua passando, se essa opção estiver ligada).'
  })
  const vote = (item: SearchItem, like: boolean) => act(async () => {
    const result = await post<VoteResult>('encounters/vote', token, { person_id: item.id, vote: like ? 'like' : 'pass' })
    setPage(old => old && { ...old, items: old.items.map(p => p.id === item.id ? { ...p, votable: false } : p) })
    setSelected(old => old && { ...old, votable: false })
    if (result.result === 'match') return `Match com ${item.name}!`
    if (result.result === 'accepted') return like ? `Você curtiu ${item.name}.` : `Você passou ${item.name}.`
    throw new ApiError(result.result, result.message || 'O Badoo pediu uma ação antes de continuar.')
  })
  const openFull = (item: SearchItem) => act(async () => {
    setFull(await request<Person>(`profile?person_id=${encodeURIComponent(item.id)}`, token))
    return 'Perfil completo carregado.'
  })

  const rule = ruleOf(form)
  const filtering = rule.terms.length + rule.exclude.length + rule.hashtags.length > 0 || rule.contact
  const scanState = stats?.scan
  return <div className="search-page">
    <section className="search-index" aria-label="Índice local">
      <p><strong>{stats?.total ?? '…'}</strong> perfis no índice{stats && stats.total > 0 && <span> · {(Object.entries(stats.by_source) as [Source, number][]).map(([s, n]) => `${SOURCE_LABEL[s]} ${n}`).join(' · ')}</span>}</p>
      <small className="real-muted">Todo perfil que aparece em Por perto, Encontros, Curtiu você ou no autolike entra aqui. Fica só neste servidor e expira em {stats?.retention_days ?? 30} dias.</small>
      <div className="search-index-actions">
        <label className="search-scan"><span>Varrer Por perto</span>
          <select value={scanPages} onChange={e => setScanPages(Number(e.target.value))} aria-label="Páginas da varredura">{[1, 2, 3, 5, 10].map(n => <option key={n} value={n}>{n} pág. (~{n * 20})</option>)}</select>
        </label>
        <button className="outline-button" disabled={busy || scanState?.state === 'running'} onClick={scan}>{scanState?.state === 'running' ? `Varrendo ${scanState.done_pages ?? 0}/${scanState.pages}…` : 'Varrer'}</button>
        <button className="outline-button search-clear" disabled={busy || !stats?.total} onClick={clear}>Limpar</button>
      </div>
      {scanState && scanState.state !== 'idle' && scanState.state !== 'running' && <small className="real-muted">Última varredura: {scanState.state === 'done' ? `${scanState.profiles} perfis lidos, ${scanState.new} novos` : `parou (${scanState.error ?? scanState.state})`}{scanState.finished_at ? ` · ${ago(scanState.finished_at * 1000)}` : ''}. Folhear muitas páginas é o que mais parece robô: use pouco.</small>}
    </section>

    <div className="agent-form search-form">
      <div className="search-presets" role="group" aria-label="Atalhos">{PRESETS.map(p => <button key={p.label} type="button" className="outline-button" onClick={() => { setForm({ ...EMPTY, sources: form.sources, sort: form.sort, ...p.apply }); setExpanded(true) }}>{p.label}</button>)}</div>
      <label><span>Procurar por (um termo por linha)</span>
        <textarea rows={2} value={form.terms} placeholder={'ex.: arte*\nmúsica'} onChange={e => setForm({ terms: e.target.value })} spellCheck={false} />
      </label>
      <div className="search-modes" role="group" aria-label="Modo de busca">{MODES.map(m => <Toggle key={m.id} on={form.mode === m.id} onClick={() => setForm({ mode: m.id })}>{m.label}</Toggle>)}</div>
      <small className="real-muted agent-hint">{MODES.find(m => m.id === form.mode)?.hint} Sem diferença entre maiúsculas e acentos.</small>
      <label className="autolike-check"><input type="checkbox" checked={form.contact} onChange={e => setForm({ contact: e.target.checked })} /><span><strong>Só quem deixou contato externo</strong><small>@usuário, “insta”, “ig:”, instagram.com/…, zap/whats, telegram, telefone. Pega disfarces comuns, mas não todos.</small></span></label>
      <label><span>Hashtags na bio</span><input type="text" value={form.hashtags} placeholder="#exemplo" onChange={e => setForm({ hashtags: e.target.value })} spellCheck={false} /></label>
      {hashtags.length > 0 && <div className="search-tags" aria-label="Hashtags mais comuns no índice">{hashtags.map(h => <button key={h.tag} type="button" className={tags(form.hashtags).includes(h.tag) ? 'on' : ''} onClick={() => { const current = tags(form.hashtags); setForm({ hashtags: (current.includes(h.tag) ? current.filter(t => t !== h.tag) : [...current, h.tag]).map(t => `#${t}`).join(' ') }) }}>#{h.tag}<small>{h.count}</small></button>)}</div>}
      <button type="button" className="text-button search-more-toggle" aria-expanded={expanded} onClick={() => setExpanded(v => !v)}>{expanded ? 'Menos opções' : 'Mais opções'}<Icon name="chevron" size={15} /></button>
      {expanded && <div className="agent-auto">
        <label><span>Excluir quem tiver (um por linha)</span><textarea rows={2} value={form.exclude} onChange={e => setForm({ exclude: e.target.value })} spellCheck={false} /></label>
        <fieldset className="search-group"><legend>Procurar em</legend><div className="search-modes">{(Object.keys(FIELD_LABEL) as TextField[]).map(f => <Toggle key={f} on={form.fields.includes(f)} onClick={() => { const next = form.fields.includes(f) ? form.fields.filter(x => x !== f) : [...form.fields, f]; if (next.length) setForm({ fields: next }) }}>{FIELD_LABEL[f]}</Toggle>)}</div></fieldset>
        <fieldset className="search-group"><legend>Com vários termos</legend><div className="search-modes"><Toggle on={form.match === 'any'} onClick={() => setForm({ match: 'any' })}>Qualquer um</Toggle><Toggle on={form.match === 'all'} onClick={() => setForm({ match: 'all' })}>Todos</Toggle></div></fieldset>
        <fieldset className="search-group"><legend>Origem</legend><div className="search-modes">{(Object.keys(SOURCE_LABEL) as Source[]).map(s => <Toggle key={s} on={form.sources.includes(s)} onClick={() => setForm({ sources: form.sources.includes(s) ? form.sources.filter(x => x !== s) : [...form.sources, s] })}>{SOURCE_LABEL[s]}</Toggle>)}</div></fieldset>
        <div className="agent-range autolike-pair">
          <label><span>Idade mínima</span><input type="number" min={18} max={99} value={form.age_min} placeholder="—" onChange={e => setForm({ age_min: e.target.value })} /></label>
          <label><span>Idade máxima</span><input type="number" min={18} max={99} value={form.age_max} placeholder="—" onChange={e => setForm({ age_max: e.target.value })} /></label>
        </div>
        <label className="autolike-check"><input type="checkbox" checked={form.verified_only} onChange={e => setForm({ verified_only: e.target.checked })} /><span><strong>Só verificados</strong></span></label>
        <label><span>Ordenar por</span><select value={form.sort} onChange={e => setForm({ sort: e.target.value as Form['sort'] })}><option value="recent">Visto mais recentemente</option><option value="distance">Distância</option><option value="age">Idade</option></select></label>
      </div>}
      <div className="search-form-actions">
        <button type="button" className="outline-button" disabled={busy || !filtering} onClick={useInAutolike}>Usar como filtro do autolike</button>
        <button type="button" className="text-button" onClick={() => setForm({ ...EMPTY })}>Limpar busca</button>
      </div>
      {notice && <p className={`agent-save-note ${notice.kind}`} role="status">{notice.text}</p>}
    </div>

    {error && <div className="real-error" role="alert"><Icon name="info" size={23} /><p>{error.message}</p></div>}
    {!page && !error && <LoadingState label="Buscando no índice…" layout="list" />}
    {page && <section className="search-results" aria-live="polite">
      <p className="real-muted search-count">{page.total} de {page.scanned} perfis{filtering ? ' batem com a busca' : ''}</p>
      <div className="conversation-list">{page.items.map(item => <button className="conversation-row search-row" key={item.id} onClick={() => { setSelected(item); setFull(null); setNotice(null) }}>
        <span className="avatar medium"><RemoteImage url={item.image_url} label={`Foto de ${item.name}`} /></span>
        <span className="conversation-text">
          <strong>{item.name}{item.age != null && <>, {item.age}</>}{item.verified && <Icon name="verified" size={14} />}{item.liked_you && <em className="search-badge liked">curtiu você</em>}</strong>
          <span>{[item.distance || item.city, item.sources.map(s => SOURCE_LABEL[s]).join(', '), `visto ${ago(item.last_seen * 1000)}`].filter(Boolean).join(' · ')}</span>
          {item.hits.slice(0, 2).map((hit, i) => <Highlight key={i} hit={hit} />)}
        </span>
      </button>)}</div>
      {!page.items.length && <p className="real-empty">{page.scanned ? 'Ninguém no índice bate com essa busca.' : 'O índice está vazio. Abra Por perto ou Encontros, ou use “Varrer”, para encher.'}</p>}
      {page.next_offset != null && <button className="outline-button real-more" aria-disabled={loadingMore} onClick={more}>{loadingMore ? 'Carregando…' : 'Carregar mais'}</button>}
    </section>}

    {selected && <Modal title={selected.name} onClose={() => { setSelected(null); setFull(null) }} className="real-person-modal">
      <ProfileCard person={full ? { ...full, liked_you: selected.liked_you || full.liked_you } : asPerson(selected)} className="real-selected">
        {selected.hits.length > 0 && <div className="search-modal-hits">{selected.hits.map((hit, i) => <Highlight key={i} hit={hit} />)}</div>}
        <div className="real-profile-actions">
          {selected.votable && <>
            <button className="outline-button" disabled={busy} onClick={() => vote(selected, false)}><Icon name="dismiss" size={17} />Passar</button>
            <button className="primary-button" disabled={busy} onClick={() => vote(selected, true)}><Icon name="heart" size={17} filled />Curtir</button>
          </>}
          {selected.openable && !full && <button className="outline-button" disabled={busy} onClick={() => openFull(selected)}>Ver perfil completo</button>}
        </div>
        {notice && <p className={`agent-save-note ${notice.kind}`} role="status">{notice.text}</p>}
        <p className="real-list-note">{selected.votable ? 'Curtir e passar são enviados ao Badoo.' : 'Para curtir, o perfil precisa estar na fila de Encontros carregada agora. Perfis do Por perto não aceitam voto por aqui.'} Dados do índice, vistos {ago(selected.last_seen * 1000)}.</p>
      </ProfileCard>
    </Modal>}
  </div>
}
