// Autolike do Encontros: configuração e estado do loop que roda no servidor.
import { useEffect, useState } from 'react'
import { Icon } from '../components/Icon'
import { LoadingState } from '../components/LoadingState'
import { ApiError, put, request } from './api'
import { RemoteImage } from './PhotoGallery'
import { ago } from './agent'
import { describeRule, type TextRule } from './SearchPage'

export interface AutolikeConfig {
  enabled: boolean
  daily_limit: number; reserve: number; like_ratio: number
  delay_min: number; delay_max: number
  session_votes: number; break_min: number; break_max: number
  hour_start: number; hour_end: number
  age_min: number | null; age_max: number | null; max_distance_km: number | null
  min_photos: number; verified_only: boolean; require_about: boolean
  liked_you_always: boolean; filtered_action: 'pass' | 'skip'
  text_rule: TextRule | null
}
type State = 'off' | 'running' | 'break' | 'outside_hours' | 'done_today' | 'empty' | 'backoff' | 'halted'
interface AutolikeEvent { at: number; person_id: string | null; name: string | null; action: 'like' | 'pass' | 'skip' | 'info' | 'halt'; result: string | null; detail: string | null }
interface AutolikeView {
  config: AutolikeConfig
  status: {
    state: State; message: string | null; next_at: number | null; halted_reason: string | null
    today: { day: string; likes: number; passes: number; skipped: number; matches: number; target: number | null }
    likes_remaining: number
    recent: AutolikeEvent[]
  }
}

const STATE_LABEL: Record<State, string> = {
  off: 'Desligado', running: 'Curtindo', break: 'Pausa entre sessões', outside_hours: 'Fora do horário',
  done_today: 'Pronto por hoje', empty: 'Fila vazia', backoff: 'Aguardando após erro', halted: 'Parado por segurança',
}
const ACTION_LABEL: Record<AutolikeEvent['action'], string> = { like: 'Curtiu', pass: 'Passou', skip: 'Pulou', info: 'Aviso', halt: 'Parou' }

function until(seconds: number | null) {
  if (!seconds) return null
  const left = Math.max(0, Math.round(seconds - Date.now() / 1000))
  if (left < 60) return `em ${left} s`
  if (left < 3600) return `em ${Math.round(left / 60)} min`
  return `em ${Math.floor(left / 3600)} h ${Math.round((left % 3600) / 60)} min`
}

function NumberField({ label, value, min, max, onChange, hint, optional }: { label: string; value: number | null; min: number; max: number; onChange: (v: number | null) => void; hint?: string; optional?: boolean }) {
  return <label><span>{label}</span>
    <input type="number" min={min} max={max} value={value ?? ''} placeholder={optional ? 'sem limite' : undefined}
      onChange={e => onChange(e.target.value === '' ? (optional ? null : min) : Number(e.target.value))} />
    {hint && <small className="real-muted agent-hint">{hint}</small>}
  </label>
}

function Range({ label, min, max, a, b, onA, onB, hint }: { label: string; min: number; max: number; a: number; b: number; onA: (v: number) => void; onB: (v: number) => void; hint?: string }) {
  return <label><span>{label}</span>
    <div className="agent-range">
      <input type="number" min={min} max={max} value={a} onChange={e => onA(Number(e.target.value))} aria-label={`${label}: mínimo`} />
      <em>a</em>
      <input type="number" min={min} max={max} value={b} onChange={e => onB(Number(e.target.value))} aria-label={`${label}: máximo`} />
    </div>
    {hint && <small className="real-muted agent-hint">{hint}</small>}
  </label>
}

function Check({ label, checked, onChange, hint }: { label: string; checked: boolean; onChange: (v: boolean) => void; hint?: string }) {
  return <label className="autolike-check"><input type="checkbox" checked={checked} onChange={e => onChange(e.target.checked)} /><span><strong>{label}</strong>{hint && <small>{hint}</small>}</span></label>
}

type HistoryKind = 'likes' | 'matches' | 'passes' | 'all'
interface HistoryEntry { at: number; person_id: string; name: string; age: number | null; city: string | null; image_url: string | null; action: 'like' | 'pass'; match: boolean; reason: string | null }
interface HistoryPage { items: HistoryEntry[]; total: number; likes: number; passes: number; matches: number; next_offset: number | null }
const KINDS: { id: HistoryKind; label: string }[] = [
  { id: 'likes', label: 'Curtidos' }, { id: 'matches', label: 'Matches' }, { id: 'passes', label: 'Passados' }, { id: 'all', label: 'Todos' },
]

function when(seconds: number) {
  return new Date(seconds * 1000).toLocaleString('pt-BR', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' })
}

function History({ token, revision }: { token: string; revision: number }) {
  const [kind, setKind] = useState<HistoryKind>('likes')
  const [search, setSearch] = useState('')
  const [page, setPage] = useState<HistoryPage | null>(null)
  const [error, setError] = useState<Error | null>(null)
  const [loadingMore, setLoadingMore] = useState(false)
  const path = (offset: number) => `autolike/history?kind=${kind}&limit=30&offset=${offset}${search.trim() ? `&q=${encodeURIComponent(search.trim())}` : ''}`

  useEffect(() => {
    let stopped = false
    const timer = window.setTimeout(() => {
      request<HistoryPage>(path(0), token).then(data => { if (!stopped) { setPage(data); setError(null) } })
        .catch(reason => { if (!stopped) setError(reason instanceof Error ? reason : new Error('Não foi possível ler o histórico.')) })
    }, search ? 250 : 0)
    return () => { stopped = true; window.clearTimeout(timer) }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token, revision, kind, search])

  async function more() {
    if (!page?.next_offset || loadingMore) return
    setLoadingMore(true)
    try {
      const data = await request<HistoryPage>(path(page.next_offset), token)
      setPage({ ...data, items: [...page.items, ...data.items] })
    } catch (reason) { setError(reason instanceof Error ? reason : new Error('Não foi possível ler o histórico.')) }
    finally { setLoadingMore(false) }
  }

  const rate = page && page.likes ? Math.round((page.matches / page.likes) * 100) : 0
  return <div className="autolike-history">
    {page && <dl className="autolike-stats autolike-history-stats">
      <div><dt>Curtidos</dt><dd>{page.likes}</dd></div>
      <div><dt>Matches</dt><dd>{page.matches}</dd></div>
      <div><dt>Taxa</dt><dd>{rate}<small>%</small></dd></div>
      <div><dt>Passados</dt><dd>{page.passes}</dd></div>
    </dl>}
    <div className="autolike-kinds" role="group" aria-label="Filtrar histórico">
      {KINDS.map(item => <button key={item.id} className={kind === item.id ? 'on' : ''} aria-pressed={kind === item.id} onClick={() => setKind(item.id)}>{item.label}</button>)}
    </div>
    <label className="chat-search"><Icon name="search" size={19} /><input placeholder="Buscar pelo nome" aria-label="Buscar no histórico pelo nome" value={search} onChange={event => setSearch(event.target.value)} /></label>
    {error && <div className="real-error" role="alert"><Icon name="info" size={23} /><p>{error.message}</p></div>}
    {!page && !error && <LoadingState label="Lendo o histórico…" layout="list" />}
    {page && <>
      <p className="real-muted autolike-history-count">{page.total} {page.total === 1 ? 'perfil' : 'perfis'}</p>
      <div className="conversation-list">{page.items.map(entry => <div className="conversation-row autolike-history-row" key={`${entry.person_id}-${entry.at}`}>
        <span className="avatar medium"><RemoteImage url={entry.image_url} label={`Foto de ${entry.name}`} /></span>
        <span className="conversation-text">
          <strong>{entry.name}{entry.age != null && <>, {entry.age}</>}{entry.match && <em className="autolike-match">match</em>}</strong>
          <span>{[entry.action === 'like' ? 'Curtiu' : 'Passou', entry.city, entry.reason].filter(Boolean).join(' · ')}</span>
        </span>
        <small className="autolike-history-when">{when(entry.at)}</small>
      </div>)}</div>
      {!page.items.length && <p className="real-empty">{search ? 'Ninguém com esse nome no histórico.' : 'Nada por aqui ainda. Os votos do autolike aparecem nesta lista.'}</p>}
      {page.next_offset != null && <button className="outline-button real-more" aria-disabled={loadingMore} onClick={more}>{loadingMore ? 'Carregando…' : 'Carregar mais'}</button>}
      <p className="real-list-note">Só os votos dados pelo autolike. “Match” é o que o Badoo respondeu na hora do voto; matches que acontecem depois aparecem em Conversas.</p>
    </>}
  </div>
}

export function AutolikePage({ token, revision, onOpenSearch }: { token: string; revision: number; onOpenSearch?: () => void }) {
  const [tab, setTab] = useState<'panel' | 'history'>('panel')
  return <div className="agent-page">
    <nav className="agent-tabs" aria-label="Seções do autolike">
      {([['panel', 'Painel'], ['history', 'Histórico']] as const).map(([id, label]) => <button key={id} className={tab === id ? 'on' : ''} aria-current={tab === id ? 'page' : undefined} onClick={() => setTab(id)}>{label}</button>)}
    </nav>
    {tab === 'panel' ? <Panel token={token} revision={revision} onOpenSearch={onOpenSearch} /> : <History token={token} revision={revision} />}
  </div>
}

function Panel({ token, revision, onOpenSearch }: { token: string; revision: number; onOpenSearch?: () => void }) {
  const [view, setView] = useState<AutolikeView | null>(null)
  const [form, setForm] = useState<AutolikeConfig | null>(null)
  const [error, setError] = useState<Error | null>(null)
  const [saving, setSaving] = useState(false)
  const [note, setNote] = useState<{ kind: 'ok' | 'error'; text: string } | null>(null)
  const [, tick] = useState(0)

  useEffect(() => {
    let stopped = false
    const load = () => request<AutolikeView>('autolike', token).then(data => {
      if (stopped) return
      setView(data); setError(null)
      setForm(old => old ?? data.config)
    }).catch(reason => { if (!stopped) setError(reason instanceof Error ? reason : new Error('Não foi possível consultar o autolike.')) })
    void load()
    const timer = window.setInterval(load, 10000)
    const clock = window.setInterval(() => tick(value => value + 1), 1000)
    return () => { stopped = true; window.clearInterval(timer); window.clearInterval(clock) }
  }, [token, revision])

  if (!view || !form) return error ? <div className="real-error" role="alert"><Icon name="info" size={23} /><p>{error.message}</p></div> : <LoadingState label="Consultando o autolike…" layout="list" />

  const set = <K extends keyof AutolikeConfig>(key: K, value: AutolikeConfig[K]) => setForm({ ...form, [key]: value })
  const changed = JSON.stringify({ ...form, enabled: view.config.enabled }) !== JSON.stringify(view.config)

  async function save(next: AutolikeConfig) {
    setSaving(true); setNote(null)
    try {
      const data = await put<AutolikeView>('autolike', token, next)
      setView(data); setForm(data.config)
      setNote({ kind: 'ok', text: next.enabled === view!.config.enabled ? 'Configuração salva.' : next.enabled ? 'Autolike ligado. Ele roda no servidor, mesmo com esta página fechada.' : 'Autolike desligado.' })
    } catch (reason) {
      setNote({ kind: 'error', text: reason instanceof ApiError && reason.code === 'INVALID_PARAMETERS' ? 'Algum valor está fora dos limites seguros (ex.: mínimo maior que o máximo, espera abaixo de 6 s).' : reason instanceof Error ? reason.message : 'Não foi possível salvar.' })
    } finally { setSaving(false) }
  }

  const { status } = view
  const today = status.today
  const next = until(status.next_at)
  return <>
    <section className={`autolike-status state-${status.state}`} aria-live="polite">
      <div className="autolike-status-head">
        <span className="autolike-dot" aria-hidden="true" />
        <strong>{STATE_LABEL[status.state]}</strong>
        {next && status.state !== 'off' && status.state !== 'halted' && <small>próxima ação {next}</small>}
      </div>
      {status.message && <p>{status.message}</p>}
      {status.state === 'halted' && <p className="autolike-halted">O Badoo deu um sinal ({status.halted_reason}). Abra o app, resolva o que ele pedir e só então ligue de novo.</p>}
      <dl className="autolike-stats">
        <div><dt>Likes hoje</dt><dd>{today.likes}{today.target ? <small>/{today.target}</small> : null}</dd></div>
        <div><dt>Passou</dt><dd>{today.passes}</dd></div>
        <div><dt>Matches</dt><dd>{today.matches}</dd></div>
        <div><dt>Cota</dt><dd>{status.likes_remaining}</dd></div>
      </dl>
      <button className={view.config.enabled ? 'outline-button' : 'primary-button'} disabled={saving} onClick={() => save({ ...(changed ? form : view.config), enabled: !view.config.enabled })}>
        {saving ? 'Salvando…' : view.config.enabled ? 'Desligar autolike' : changed ? 'Salvar e ligar' : 'Ligar autolike'}
      </button>
    </section>

    <div className="agent-form">
      <p className="real-muted agent-hint">Roda no servidor com a sua sessão: curte perfis do Encontros no ritmo abaixo, só dentro do horário, com pausas e parada automática a qualquer sinal do Badoo (captcha, verificação, bloqueio). Valores conservadores reduzem o risco, mas não o zeram.</p>

      <h3 className="agent-section-title">Volume</h3>
      <NumberField label="Limite de likes por dia" min={1} max={150} value={form.daily_limit} onChange={v => set('daily_limit', v ?? 1)} hint="A meta de cada dia é sorteada entre 80% e 100% deste valor." />
      <NumberField label="Reserva para você" min={0} max={100} value={form.reserve} onChange={v => set('reserve', v ?? 0)} hint="O autolike para quando a cota do Badoo chega a este número." />
      <NumberField label="Curtir (% dos perfis aprovados)" min={10} max={100} value={form.like_ratio} onChange={v => set('like_ratio', v ?? 10)} hint="O resto recebe “passar”. Curtir 100% de tudo é um padrão típico de robô." />

      <h3 className="agent-section-title">Ritmo</h3>
      <Range label="Tempo em cada perfil (segundos)" min={6} max={1800} a={form.delay_min} b={form.delay_max} onA={v => set('delay_min', v)} onB={v => set('delay_max', v)} hint="Espera aleatória antes de cada voto, como quem olha as fotos." />
      <NumberField label="Votos por sessão (máximo)" min={1} max={60} value={form.session_votes} onChange={v => set('session_votes', v ?? 1)} hint="Cada sessão tem entre 60% e 100% disso; depois vem uma pausa." />
      <Range label="Pausa entre sessões (minutos)" min={5} max={1440} a={form.break_min} b={form.break_max} onA={v => set('break_min', v)} onB={v => set('break_max', v)} />
      <Range label="Horário ativo (h, fuso de São Paulo)" min={0} max={24} a={form.hour_start} b={form.hour_end} onA={v => set('hour_start', v)} onB={v => set('hour_end', v)} hint="Ex.: 9 a 23. Início maior que o fim atravessa a meia-noite (20 a 2)." />

      <h3 className="agent-section-title">Filtros</h3>
      <div className="agent-range autolike-pair">
        <NumberField label="Idade mínima" min={18} max={99} optional value={form.age_min} onChange={v => set('age_min', v)} />
        <NumberField label="Idade máxima" min={18} max={99} optional value={form.age_max} onChange={v => set('age_max', v)} />
      </div>
      <NumberField label="Distância máxima (km)" min={1} max={1000} optional value={form.max_distance_km} onChange={v => set('max_distance_km', v)} hint="Perfis sem distância informada não passam neste filtro." />
      <NumberField label="Mínimo de fotos" min={0} max={10} value={form.min_photos} onChange={v => set('min_photos', v ?? 0)} />
      <Check label="Só perfis verificados" checked={form.verified_only} onChange={v => set('verified_only', v)} />
      <Check label="Só perfis com bio" checked={form.require_about} onChange={v => set('require_about', v)} />
      <Check label="Sempre curtir quem já curtiu você" checked={form.liked_you_always} onChange={v => set('liked_you_always', v)} hint="Quando o Badoo informa (costuma exigir premium). Ignora os filtros." />
      <div className="autolike-rule">
        <span><strong>Regra de texto (busca avançada)</strong><small>{form.text_rule ? describeRule(form.text_rule) : 'Nenhuma. Monte uma busca em Busca avançada e use “Usar como filtro do autolike”.'}</small></span>
        <div>{onOpenSearch && <button type="button" className="outline-button" onClick={onOpenSearch}>{form.text_rule ? 'Editar na busca' : 'Abrir busca'}</button>}{form.text_rule && <button type="button" className="text-button" onClick={() => set('text_rule', null)}>Remover</button>}</div>
      </div>
      <fieldset className="agent-choice">
        <legend>Perfis que não passam nos filtros</legend>
        <label className={form.filtered_action === 'pass' ? 'on' : ''}><input type="radio" name="filtered" checked={form.filtered_action === 'pass'} onChange={() => set('filtered_action', 'pass')} /><span><strong>Passar</strong><small>Vota “não”, como no app. A pessoa sai da sua fila.</small></span></label>
        <label className={form.filtered_action === 'skip' ? 'on' : ''}><input type="radio" name="filtered" checked={form.filtered_action === 'skip'} onChange={() => set('filtered_action', 'skip')} /><span><strong>Pular sem votar</strong><small>Não envia nada. O perfil pode voltar depois.</small></span></label>
      </fieldset>

      {note && <p className={`agent-save-note ${note.kind}`} role="status">{note.text}</p>}
      <button className="primary-button" disabled={saving || !changed} onClick={() => save({ ...form, enabled: view.config.enabled })}>{saving ? 'Salvando…' : 'Salvar configuração'}</button>
    </div>

    {!!status.recent.length && <section className="agent-recent">
      <h3>Recentes</h3>
      {status.recent.map((event, index) => <div className={`agent-recent-row autolike-${event.action}`} key={`${event.at}-${index}`}>
        <span><strong>{ACTION_LABEL[event.action]}{event.name ? ` · ${event.name}` : ''}</strong><small>{event.result === 'match' ? 'match! · ' : ''}{ago(event.at * 1000)}</small></span>
        {event.detail && <p>{event.detail}</p>}
      </div>)}
    </section>}
  </>
}
