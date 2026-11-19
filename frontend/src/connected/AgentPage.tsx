import { useEffect, useRef, useState } from 'react'
import { Icon } from '../components/Icon'
import { Modal } from '../components/Modal'
import { del, post, put, request } from './api'
import { RemoteImage } from './PhotoGallery'
import { DraftCard } from './DraftCard'
import { AnswersTab } from './AnswersTab'
import { LoadingState } from '../components/LoadingState'
import { readCache, sameData, writeCache } from './cache'
import { query } from './query'
import {
  ago, isRedisMissing, pokeActivity, requestRegen, scopeOf, SCOPES, SCOPE_LABEL, TARGET_LABEL, STATUS_LABEL, MODE_LABEL, VERDICT_LABEL, INTENT_LABEL,
  EFFORT_LABEL, PROVIDER_LABEL, STAGES, effectiveStage, sameStages,
  type AgentSettings, type InboxStatus, type SweepStatus, type StageChoice, type StageId, type ChatGptModel, type ChatGptStatus, type Draft, type LocalModel, type PersonDetail, type PersonSummary, type PromptItem, type RegenRequest, type RegenScope, type RegenTarget, type Version,
} from './agent'

type Tab = 'drafts' | 'review' | 'model' | 'regen' | 'prompts' | 'people' | 'answers'
const TABS: { id: Tab; label: string }[] = [
  { id: 'drafts', label: 'Rascunhos' },
  { id: 'review', label: 'Revisão' },
  { id: 'model', label: 'Modelo' },
  { id: 'regen', label: 'Regerar' },
  { id: 'answers', label: 'Informações autorizadas' },
  { id: 'prompts', label: 'Prompts' },
  { id: 'people', label: 'Pessoas' },
]

function useLoad<T>(path: string | null, token: string, revision: number) {
  const [data, setData] = useState<T | null>(() => path ? readCache<T>(path) : null)
  const [error, setError] = useState<Error | null>(null)
  const [loading, setLoading] = useState(true)
  const loadedRevision = useRef(revision)
  useEffect(() => {
    const controller = new AbortController()
    if (!path) { setLoading(false); return }
    setData(readCache<T>(path))
    setLoading(true); setError(null)
    const force = loadedRevision.current !== revision
    loadedRevision.current = revision
    query<T>(path, token, { force })
      .then(result => { if (!controller.signal.aborted) setData(old => sameData(old, result) ? old : result) })
      .catch(reason => { if (!controller.signal.aborted) setError(reason instanceof Error ? reason : new Error('Falha ao carregar.')) })
      .finally(() => { if (!controller.signal.aborted) setLoading(false) })
    return () => controller.abort()
  }, [path, token, revision])
  return { data, setData, error, loading }
}

function Problem({ error }: { error: Error }) {
  return <div className="real-error" role="alert"><Icon name="info" size={21} /><p>{isRedisMissing(error)
    ? 'O agente precisa do Redis: ponha REDIS_URL e WATCHER_ENABLED=1 no .env e reinicie o make api.'
    : error.message}</p></div>
}

function Loading() {
  return <LoadingState label="Carregando…" layout="list" />
}

export function AgentPage({ token, pending, onDecided, revision }: {
  token: string
  pending: Draft[] | null
  onDecided: () => void
  revision: number
}) {
  const [tab, setTab] = useState<Tab>('drafts')
  return <div className="agent-page">
    <nav className="agent-tabs" aria-label="Seções do agente">{TABS.map(item => <button key={item.id} className={tab === item.id ? 'on' : ''} aria-label={item.label} aria-describedby={item.id === 'drafts' && pending?.length ? 'agent-tab-pending-description' : undefined} aria-current={tab === item.id ? 'page' : undefined} onClick={() => setTab(item.id)}>
      {item.label}{item.id === 'drafts' && !!pending?.length && <><b aria-hidden="true">{pending.length}</b><span className="sr-only" id="agent-tab-pending-description">{pending.length} rascunho(s) pendente(s)</span></>}
    </button>)}</nav>
    {tab === 'drafts' && <DraftsTab token={token} pending={pending} onDecided={onDecided} revision={revision} />}
    {tab === 'review' && <SettingsTab token={token} revision={revision} section="review" />}
    {tab === 'model' && <SettingsTab token={token} revision={revision} section="model" />}
    {tab === 'regen' && <RegenTab token={token} revision={revision} pending={pending} onDecided={onDecided} />}
    {tab === 'answers' && <AnswersTab token={token} />}
    {tab === 'prompts' && <PromptsTab token={token} revision={revision} />}
    {tab === 'people' && <PeopleTab token={token} revision={revision} />}
  </div>
}

function DraftsTab({ token, pending, onDecided, revision }: { token: string; pending: Draft[] | null; onDecided: () => void; revision: number }) {
  const [local, setLocal] = useState(0)
  const recent = useLoad<Draft[]>('drafts/recent', token, revision + local)
  const [done, setDone] = useState<string[]>([])
  const visible = (pending ?? []).filter(draft => !done.includes(draft.draft_id))
  return <>
    <p className="real-list-note">O agente lê as conversas novas, monta a persona de cada pessoa e sugere a resposta. Nada é enviado sem a sua aprovação, a menos que o modo automático esteja ligado em Revisão.</p>
    <SweepPanel token={token} />
    {recent.error && <Problem error={recent.error} />}
    {pending === null && !recent.error && <Loading />}
    {visible.map(draft => <DraftCard key={draft.draft_id} draft={draft} token={token} onDone={() => { setDone(old => [...old, draft.draft_id]); onDecided(); setTimeout(() => setLocal(v => v + 1), 4000) }} />)}
    {pending && !visible.length && <div className="real-empty"><Icon name="check" size={32} /><p>Nenhum rascunho esperando você.</p></div>}
    {!!recent.data?.length && <section className="agent-recent">
      <h3>Recentes</h3>
      {recent.data.filter(d => d.status !== 'pending').map(draft => <div className={`agent-recent-row status-${draft.status}`} key={draft.draft_id}>
        <span><strong>{draft.name || 'Conversa'}</strong><small>{STATUS_LABEL[draft.status]}{draft.detail ? ` · ${draft.detail}` : ''} · {ago(draft.created_at)}</small></span>
        <p>{draft.text || '—'}</p>
      </div>)}
    </section>}
  </>
}

function sweepSummary(s: SweepStatus) {
  const counts = `${s.checked} conferida${s.checked === 1 ? '' : 's'} · ${s.openers} abertura${s.openers === 1 ? '' : 's'} · ${s.replies} sem resposta`
  if (s.state === 'running') return `Varrendo… ${counts}`
  if (s.state === 'done') return `Concluída: ${counts}. O agente gera os rascunhos aos poucos.`
  if (s.state === 'idle') return null
  return `Interrompida (${s.error ?? s.state}): ${counts}`
}

// Varredura: matches sem conversa e conversas em que a última fala é dela.
function SweepPanel({ token }: { token: string }) {
  const [status, setStatus] = useState<SweepStatus | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  async function load() {
    try { setStatus((await request<InboxStatus>('inbox', token)).sweep) } catch { /* sem fila: o painel some */ }
  }
  useEffect(() => { void load() }, [token])
  useEffect(() => {
    if (status?.state !== 'running') return
    const timer = window.setInterval(() => { void load() }, 3000)
    return () => window.clearInterval(timer)
  }, [status?.state])
  async function start() {
    setBusy(true); setError(null)
    try { setStatus(await post<SweepStatus>('inbox/sweep', token, {})); pokeActivity() }
    catch (reason) { setError(reason instanceof Error ? reason.message : 'Não foi possível iniciar a varredura.') }
    finally { setBusy(false) }
  }
  if (!status) return null
  const running = status.state === 'running'
  const summary = sweepSummary(status)
  return <section className="agent-sweep" aria-labelledby="agent-sweep-title">
    <strong id="agent-sweep-title">Matches sem conversa e conversas sem resposta</strong>
    <p>Confere a barra de matches e as suas conversas, e põe na fila quem você ainda não chamou e quem está esperando resposta sua. Abre o histórico de cada conversa, no ritmo normal do app. Só gera rascunhos.</p>
    {summary && <p role="status">{summary}</p>}
    {error && <p className="agent-error" role="alert">{error}</p>}
    <button type="button" className="primary-button" disabled={busy || running} onClick={start}>{running ? 'Varrendo…' : busy ? 'Iniciando…' : 'Buscar e gerar rascunhos'}</button>
  </section>
}

function SettingsTab({ token, revision, section }: { token: string; revision: number; section: 'review' | 'model' }) {
  const settings = useLoad<AgentSettings>('agent/settings', token, revision)
  const [form, setForm] = useState<AgentSettings | null>(null)
  const needsOllama = !!form && (form.provider === 'ollama' || Object.values(form.stages).some(s => s?.provider === 'ollama'))
  const models = useLoad<LocalModel[]>(section === 'model' && needsOllama ? 'agent/models' : null, token, revision)
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState<{ kind: 'ok' | 'error'; text: string } | null>(null)
  useEffect(() => { if (settings.data) setForm(settings.data) }, [settings.data])
  const baseline = settings.data
  const modelKeys = ['provider', 'model', 'vision_model', 'chatgpt_model', 'chatgpt_vision_model', 'chatgpt_effort'] as const
  const modelChanged = !!form && !!baseline && (modelKeys.some(key => form[key] !== baseline[key]) || !sameStages(form.stages, baseline.stages))

  useEffect(() => {
    if (section !== 'model' || modelChanged || saving) return
    let active = true
    function refresh() {
      if (document.hidden) return
      void query<AgentSettings>('agent/settings', token, { force: true })
        .then(data => { if (active) settings.setData(old => sameData(old, data) ? old : data) })
        .catch(() => { /* A próxima atualização pode recuperar uma falha transitória. */ })
    }
    window.addEventListener('focus', refresh)
    const timer = window.setInterval(refresh, 5000)
    return () => {
      active = false
      window.removeEventListener('focus', refresh)
      window.clearInterval(timer)
    }
  }, [section, modelChanged, saving, token, settings.setData])

  async function save(changes: Partial<Omit<AgentSettings, 'stages'>> & { stages?: Partial<Record<StageId, StageChoice | null>> }) {
    setSaving(true); setMessage(null)
    try {
      const updated = await put<AgentSettings>('agent/settings', token, changes)
      writeCache('agent/settings', updated)
      settings.setData(updated); setForm(updated)
      setMessage({ kind: 'ok', text: 'Salvo. Vale a partir do próximo job do agente.' })
    } catch (reason) {
      setMessage({ kind: 'error', text: reason instanceof Error ? reason.message : 'Não foi possível salvar.' })
    } finally { setSaving(false) }
  }

  if (settings.error) return <Problem error={settings.error} />
  if (!form) return <Loading />
  const list = models.data ?? []
  const status = message && <p className={`agent-save-note ${message.kind}`} role="status">{message.text}</p>

  if (section === 'review') {
    const changed = settings.data && (['review_mode', 'auto_delay_min', 'auto_delay_max', 'auto_max_per_hour'] as const).some(k => form[k] !== settings.data![k])
    return <div className="agent-form">
      <fieldset className="agent-choice">
        <legend>Como os rascunhos são enviados</legend>
        <label className={form.review_mode === 'manual' ? 'on' : ''}><input type="radio" name="mode" checked={form.review_mode === 'manual'} onChange={() => setForm({ ...form, review_mode: 'manual' })} /><span><strong>Aprovação no frontend</strong><small>Você confere cada resposta aqui, na aba Rascunhos ou dentro da conversa, antes de enviar.</small></span></label>
        <label className={form.review_mode === 'auto' ? 'on' : ''}><input type="radio" name="mode" checked={form.review_mode === 'auto'} onChange={() => setForm({ ...form, review_mode: 'auto' })} /><span><strong>Automático</strong><small>O agente envia sem conferir. Rascunhos marcados com ⚠ (telefone, endereço, pergunta se é bot, dinheiro, conteúdo explícito) continuam esperando você.</small></span></label>
      </fieldset>
      {form.review_mode === 'auto' && <div className="agent-auto">
        <label><span>Espera antes de responder (segundos)</span><div className="agent-range"><input type="number" min={0} max={3600} value={form.auto_delay_min} onChange={e => setForm({ ...form, auto_delay_min: Number(e.target.value) })} aria-label="Espera mínima" /><em>a</em><input type="number" min={0} max={3600} value={form.auto_delay_max} onChange={e => setForm({ ...form, auto_delay_max: Number(e.target.value) })} aria-label="Espera máxima" /></div><small className="real-muted">Um valor aleatório nesse intervalo, para não responder no mesmo segundo.</small></label>
        <label><span>Máximo de envios automáticos por hora</span><input type="number" min={1} max={60} value={form.auto_max_per_hour} onChange={e => setForm({ ...form, auto_max_per_hour: Number(e.target.value) })} /><small className="real-muted">Acima disso, os rascunhos voltam para aprovação manual. Muitas mensagens seguidas são o gatilho clássico de moderação do Badoo.</small></label>
      </div>}
      {status}
      <button className="primary-button" disabled={saving || !changed} onClick={() => save({ review_mode: form.review_mode, auto_delay_min: form.auto_delay_min, auto_delay_max: form.auto_delay_max, auto_max_per_hour: form.auto_max_per_hour })}>{saving ? 'Salvando…' : 'Salvar'}</button>
    </div>
  }

  const known = (name: string) => list.some(m => m.name === name)
  const providerSelect = <label><span>Provedor padrão</span><select aria-label="Provedor" value={form.provider} onChange={e => setForm({ ...form, provider: e.target.value })}>
    {form.providers.map(p => <option key={p.id} value={p.id} disabled={!p.available}>{p.label}{p.available ? '' : p.id === 'chatgpt_browser' ? ' (instale o Codex CLI)' : ' (indisponível)'}</option>)}
  </select></label>
  function saveModels() {
    if (!form || !baseline) return
    const stages = Object.fromEntries(STAGES
      .filter(({ id }) => !sameData(form.stages[id] ?? null, baseline.stages[id] ?? null))
      .map(({ id }) => [id, form.stages[id] ?? null]))
    const changes = Object.fromEntries(modelKeys
      .filter(key => form[key] !== baseline[key])
      .map(key => [key, form[key] ?? '']))
    void save({ ...changes, stages })
  }
  const stagesPanel = <StagesPanel token={token} form={form} setForm={setForm} ollama={models.data} ollamaError={models.error} />
  if (form.provider === 'chatgpt_browser') return <div className="agent-form">
    {providerSelect}
    <ChatGptPanel token={token} form={form} setForm={setForm} />
    {stagesPanel}
    {status}
    <button className="primary-button" disabled={saving || !modelChanged} onClick={saveModels}>{saving ? 'Salvando…' : 'Salvar'}</button>
  </div>
  return <div className="agent-form">
    {providerSelect}
    {models.error && <Problem error={models.error} />}
    {models.loading && !models.data && <Loading />}
    {list.length > 0 && <>
      <label><span>Modelo da conversa</span><select aria-label="Modelo da conversa" value={form.model} onChange={e => setForm({ ...form, model: e.target.value })}>
        {!known(form.model) && <option value={form.model}>{form.model} (não instalado)</option>}
        {list.map(m => <option key={m.name} value={m.name}>{m.name} · {m.parameters ?? `${m.size_gb} GB`}{m.tools ? '' : ' · sem ferramentas'}</option>)}
      </select></label>
      <label><span>Modelo de visão (fotos)</span><select aria-label="Modelo de visão (fotos)" value={form.vision_model} onChange={e => setForm({ ...form, vision_model: e.target.value })}>
        {!known(form.vision_model) && <option value={form.vision_model}>{form.vision_model} (não instalado)</option>}
        {list.filter(m => m.vision).map(m => <option key={m.name} value={m.name}>{m.name} · {m.parameters ?? `${m.size_gb} GB`}</option>)}
      </select></label>
      <div className="agent-models">{list.map(m => <div key={m.name} className={m.name === form.model || m.name === form.vision_model ? 'on' : ''}>
        <strong>{m.name}</strong><small>{m.size_gb} GB{m.parameters ? ` · ${m.parameters}` : ''}</small>
        <span>{m.vision && <i>visão</i>}{m.tools && <i>ferramentas</i>}</span>
      </div>)}</div>
      <p className="real-muted agent-hint">Use o mesmo modelo nos dois campos para não trocar de modelo na GPU a cada etapa. Trocar o modelo refaz as análises de cada pessoa na próxima mensagem dela. Modelos sem ferramentas não conseguem consultar hora, localização ou fotos.</p>
    </>}
    {stagesPanel}
    {status}
    <button className="primary-button" disabled={saving || !modelChanged} onClick={saveModels}>{saving ? 'Salvando…' : 'Salvar'}</button>
  </div>
}

function StagesPanel({ token, form, setForm, ollama, ollamaError }: {
  token: string; form: AgentSettings; setForm: (next: AgentSettings) => void; ollama: LocalModel[] | null; ollamaError: Error | null
}) {
  const usesChatGpt = Object.values(form.stages).some(s => s?.provider === 'chatgpt_browser')
  const [chatgpt, setChatgpt] = useState<ChatGptModel[] | null>(null)
  const [error, setError] = useState<string | null>(null)
  useEffect(() => {
    if (!usesChatGpt || chatgpt) return
    request<ChatGptModel[]>('agent/chatgpt/models', token)
      .then(list => { setChatgpt(list); setError(null) })
      .catch(reason => setError(reason instanceof Error ? reason.message : 'Não foi possível listar os modelos do ChatGPT.'))
  }, [usesChatGpt, chatgpt, token])

  function set(id: StageId, next: StageChoice | null) {
    const stages = { ...form.stages }
    if (next) stages[id] = next
    else delete stages[id]
    setForm({ ...form, stages })
  }
  const custom = STAGES.filter(({ id }) => form.stages[id]).length
  const mixedOllama = new Set(STAGES.map(({ id }) => effectiveStage(form, id)).filter(c => c.provider === 'ollama').map(c => c.model)).size > 1

  return <section className="agent-stages" aria-labelledby="agent-stages-title">
    <div className="agent-stages-head">
      <h3 id="agent-stages-title">Modelo por etapa</h3>
      <small>{custom ? `${custom} etapa${custom === 1 ? '' : 's'} com modelo próprio` : 'Todas usam o padrão'}</small>
    </div>
    <p className="real-muted agent-hint">Cada etapa pode usar outro provedor, modelo e raciocínio. Um modelo forte na estratégia custa pouco, porque ela só roda uma vez por pessoa. Trocar o modelo de uma etapa refaz só o que depende dela.</p>
    {error && <p className="agent-save-note error" role="alert">{error}</p>}
    {STAGES.map(stage => {
      const choice = form.stages[stage.id]
      const inherited = generationLabel(effectiveStage({ ...form, stages: {} }, stage.id))
      const ollamaList = (ollama ?? []).filter(m => !stage.vision || m.vision)
      const chatgptList = (chatgpt ?? []).filter(m => !stage.vision || m.vision)
      const selected = chatgpt?.find(m => m.id === choice?.model) ?? chatgpt?.find(m => m.default)
      return <div key={stage.id} className={`agent-stage ${choice ? 'on' : ''}`}>
        <div className="agent-stage-title">
          <strong>{stage.title}</strong>{stage.vision && <i>recebe fotos</i>}
          <small>{stage.hint}</small>
        </div>
        <div className="agent-stage-fields">
          <label><span>Provedor</span><select aria-label={`Provedor: ${stage.title}`} value={choice?.provider ?? ''} onChange={e => set(stage.id, e.target.value ? { provider: e.target.value, model: null, effort: null } : null)}>
            <option value="">Igual ao padrão ({inherited})</option>
            {form.providers.map(p => <option key={p.id} value={p.id} disabled={!p.available}>{p.label}</option>)}
          </select></label>
          {choice?.provider === 'ollama' && <label><span>Modelo</span><select aria-label={`Modelo: ${stage.title}`} value={choice.model ?? ''} onChange={e => set(stage.id, { ...choice, model: e.target.value || null })}>
            <option value="">Padrão ({stage.vision ? form.vision_model : form.model})</option>
            {choice.model && !ollamaList.some(m => m.name === choice.model) && <option value={choice.model}>{choice.model}{ollama ? ' (não instalado)' : ''}</option>}
            {ollamaList.map(m => <option key={m.name} value={m.name}>{m.name} · {m.parameters ?? `${m.size_gb} GB`}{m.tools || stage.vision ? '' : ' · sem ferramentas'}</option>)}
          </select>{ollamaError && <small className="real-muted">Não foi possível listar os modelos do Ollama.</small>}</label>}
          {choice?.provider === 'chatgpt_browser' && <>
            <label><span>Modelo</span><select aria-label={`Modelo: ${stage.title}`} value={choice.model ?? ''} disabled={!chatgpt} onChange={e => {
              const model = e.target.value || null
              const next = chatgpt?.find(m => m.id === model) ?? chatgpt?.find(m => m.default)
              set(stage.id, { ...choice, model, effort: choice.effort && next?.efforts.includes(choice.effort) ? choice.effort : null })
            }}>
              <option value="">Padrão do plano{chatgpt?.find(m => m.default) ? ` (${chatgpt.find(m => m.default)!.label})` : ''}</option>
              {choice.model && !chatgptList.some(m => m.id === choice.model) && <option value={choice.model}>{choice.model}{chatgpt ? ' (indisponível)' : ''}</option>}
              {chatgptList.map(m => <option key={m.id} value={m.id}>{m.label}</option>)}
            </select></label>
            <label><span>Raciocínio</span><select aria-label={`Raciocínio: ${stage.title}`} value={choice.effort ?? ''} disabled={!chatgpt} onChange={e => set(stage.id, { ...choice, effort: e.target.value || null })}>
              <option value="">Padrão do modelo{selected?.default_effort ? ` (${EFFORT_LABEL[selected.default_effort] ?? selected.default_effort})` : ''}</option>
              {choice.effort && !selected?.efforts.includes(choice.effort) && <option value={choice.effort}>{EFFORT_LABEL[choice.effort] ?? choice.effort}</option>}
              {(selected?.efforts ?? []).map(effort => <option key={effort} value={effort}>{EFFORT_LABEL[effort] ?? effort}</option>)}
            </select></label>
          </>}
        </div>
      </div>
    })}
    {mixedOllama && <p className="real-muted agent-hint">Etapas com modelos diferentes no Ollama fazem a GPU trocar de modelo durante o job, o que deixa cada rascunho mais lento.</p>}
  </section>
}

function ChatGptPanel({ token, form, setForm }: { token: string; form: AgentSettings; setForm: (next: AgentSettings) => void }) {
  const [status, setStatus] = useState<ChatGptStatus | null>(null)
  const [models, setModels] = useState<ChatGptModel[] | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)

  async function refresh() {
    try {
      const next = await request<ChatGptStatus>('agent/chatgpt', token)
      setStatus(next); setError(null)
      return next
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Não foi possível consultar o ChatGPT.')
      return null
    }
  }
  useEffect(() => { void refresh() }, [token])
  // Login em andamento: acompanha até o navegador concluir o OAuth.
  useEffect(() => {
    if (status?.login.state !== 'pending') return
    const timer = window.setInterval(() => { void refresh() }, 2000)
    return () => window.clearInterval(timer)
  }, [status?.login.state])
  useEffect(() => {
    if (!status?.logged_in) { setModels(null); return }
    request<ChatGptModel[]>('agent/chatgpt/models', token)
      .then(setModels)
      .catch(reason => setError(reason instanceof Error ? reason.message : 'Não foi possível listar os modelos.'))
  }, [status?.logged_in, token])

  async function run(action: () => Promise<unknown>) {
    setBusy(true); setError(null)
    try { await action(); await refresh() }
    catch (reason) { setError(reason instanceof Error ? reason.message : 'Falhou.') }
    finally { setBusy(false) }
  }
  const login = () => run(async () => {
    const started = await post<{ auth_url: string | null }>('agent/chatgpt/login', token, {})
    if (started.auth_url) window.open(started.auth_url, '_blank', 'noopener')
  })

  if (!status) return error ? <p className="agent-save-note error" role="alert">{error}</p> : <Loading />
  if (!status.installed) return <p className="real-muted agent-hint">O provedor ChatGPT usa o Codex CLI oficial da OpenAI. Instale com <code>npm i -g @openai/codex</code> e recarregue.</p>

  const selected = models?.find(m => m.id === form.chatgpt_model) ?? models?.find(m => m.default)
  const pending = status.login.state === 'pending'
  return <div className="agent-chatgpt">
    <div className={`agent-chatgpt-account ${status.logged_in ? 'on' : ''}`}>
      {status.logged_in
        ? <><span><strong>Conectado ao ChatGPT</strong><small>{[status.plan && `Plano ${status.plan}`, status.email].filter(Boolean).join(' · ')}</small></span>
            <button type="button" className="outline-button" disabled={busy} onClick={() => run(() => post('agent/chatgpt/logout', token, {}))}>Sair</button></>
        : pending
          ? <><span><strong>Aguardando o login no navegador…</strong><small>Conclua na aba que abriu. Se ela não abriu, <a href={status.login.auth_url ?? '#'} target="_blank" rel="noopener noreferrer">abra o login aqui</a>.</small></span>
              <button type="button" className="outline-button" disabled={busy} onClick={() => run(() => del('agent/chatgpt/login', token))}>Cancelar</button></>
          : <><span><strong>Entre com sua conta do ChatGPT</strong><small>O login é feito no navegador, pela OpenAI. O agente passa a usar os modelos do seu plano.</small></span>
              <button type="button" className="primary-button" disabled={busy} onClick={login}>Entrar com o ChatGPT</button></>}
    </div>
    {status.login.state === 'failed' && <p className="agent-save-note error" role="alert">{status.login.error ?? 'O login não foi concluído.'}</p>}
    {error && <p className="agent-save-note error" role="alert">{error}</p>}
    {status.logged_in && !models && !error && <Loading />}
    {status.logged_in && models && <>
      <label><span>Modelo da conversa</span><select aria-label="Modelo da conversa" value={form.chatgpt_model ?? ''} onChange={e => {
        const next = e.target.value || null
        const model = models.find(m => m.id === next) ?? models.find(m => m.default)
        const effort = form.chatgpt_effort && model?.efforts.includes(form.chatgpt_effort) ? form.chatgpt_effort : null
        setForm({ ...form, chatgpt_model: next, chatgpt_effort: effort })
      }}>
        <option value="">Padrão do plano{models.find(m => m.default) ? ` (${models.find(m => m.default)!.label})` : ''}</option>
        {models.map(m => <option key={m.id} value={m.id}>{m.label}</option>)}
      </select></label>
      <label><span>Raciocínio</span><select aria-label="Raciocínio" value={form.chatgpt_effort ?? ''} onChange={e => setForm({ ...form, chatgpt_effort: e.target.value || null })}>
        <option value="">Padrão do modelo{selected?.default_effort ? ` (${EFFORT_LABEL[selected.default_effort] ?? selected.default_effort})` : ''}</option>
        {(selected?.efforts ?? []).map(effort => <option key={effort} value={effort}>{EFFORT_LABEL[effort] ?? effort}</option>)}
      </select><small className="real-muted">Mais raciocínio deixa a resposta mais cuidadosa e mais lenta, e consome mais do limite do plano.</small></label>
      <label><span>Modelo de visão (fotos)</span><select aria-label="Modelo de visão (fotos)" value={form.chatgpt_vision_model ?? ''} onChange={e => setForm({ ...form, chatgpt_vision_model: e.target.value || null })}>
        <option value="">O mesmo da conversa</option>
        {models.filter(m => m.vision).map(m => <option key={m.id} value={m.id}>{m.label}</option>)}
      </select></label>
      <div className="agent-models">{models.map(m => <div key={m.id} className={m.id === (form.chatgpt_model ?? models.find(x => x.default)?.id) || m.id === form.chatgpt_vision_model ? 'on' : ''}>
        <strong>{m.label}</strong><small>{m.efforts.map(effort => EFFORT_LABEL[effort] ?? effort).join(' · ')}</small>
        <span>{m.default && <i>padrão</i>}{m.vision && <i>visão</i>}</span>
      </div>)}</div>
      <p className="real-muted agent-hint">As respostas usam o limite de uso do seu plano do ChatGPT. O login é separado do seu Codex pessoal: sair aqui não desconecta o Codex do terminal. Trocar o modelo refaz as análises de cada pessoa na próxima mensagem dela.</p>
    </>}
  </div>
}

function PromptsTab({ token, revision }: { token: string; revision: number }) {
  const [local, setLocal] = useState(0)
  const prompts = useLoad<PromptItem[]>('agent/prompts', token, revision + local)
  const [open, setOpen] = useState<string | null>(null)
  if (prompts.error) return <Problem error={prompts.error} />
  if (!prompts.data) return <Loading />
  return <>
    <p className="real-list-note">Os textos que guiam o agente. Mudanças valem no próximo job. O juiz lê o perfil uma vez por pessoa; o leitor lê a conversa a cada mensagem e escolhe o modo (recuo &gt; abertura &gt; convite &gt; casual direto &gt; flerte &gt; sério &gt; rapport); o redator usa as regras gerais mais o texto do modo. Editar uma análise, o juiz ou o que você procura refaz só o que depende disso, na próxima mensagem de cada pessoa.</p>
    <div className="agent-prompts">{prompts.data.map((item, index) => <div key={`${item.key}-${local}`}>
      {item.group !== prompts.data![index - 1]?.group && <h3 className="agent-prompt-group">{item.group}</h3>}
      <PromptEditor item={item} token={token} open={open === item.key} onToggle={() => setOpen(open === item.key ? null : item.key)} onSaved={() => setLocal(v => v + 1)} />
    </div>)}</div>
  </>
}

function PromptEditor({ item, token, open, onToggle, onSaved }: { item: PromptItem; token: string; open: boolean; onToggle: () => void; onSaved: () => void }) {
  const [text, setText] = useState(item.text)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  async function run(action: () => Promise<unknown>) {
    setBusy(true); setError(null)
    try { await action(); onSaved() } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Não foi possível salvar.')
    } finally { setBusy(false) }
  }
  return <section className={`agent-prompt ${open ? 'open' : ''}`}>
    <button className="agent-prompt-head" aria-expanded={open} onClick={onToggle}>
      <span><strong>{item.title}{item.edited && <em>editado</em>}</strong><small>{item.description}</small></span>
      <Icon name="chevron" size={18} />
    </button>
    {open && <div className="agent-prompt-body">
      <textarea value={text} rows={14} spellCheck={false} onChange={e => setText(e.target.value)} aria-label={`Texto do prompt ${item.title}`} />
      <small className="real-muted">{text.length} caracteres</small>
      {error && <p className="agent-error" role="alert">{error}</p>}
      <div className="agent-draft-actions">
        <button className="outline-button" disabled={busy || !item.edited} onClick={() => run(() => del(`agent/prompts/${item.key}`, token))}>Restaurar padrão</button>
        <button className="agent-send" disabled={busy || text === item.text || text.trim().length < 20} onClick={() => run(() => put(`agent/prompts/${item.key}`, token, { text }))}>{busy ? 'Salvando…' : 'Salvar'}</button>
      </div>
    </div>}
  </section>
}

const ANALYSIS_LABELS: Record<string, string> = {
  resumo: 'Resumo', padroes_das_fotos: 'Estilo de vida pelas fotos', tracos: 'Traços', valores: 'Valores', humor: 'Humor',
  como_se_apresenta: 'Como se apresenta', o_que_engaja: 'O que engaja', o_que_afasta: 'O que afasta', interesses: 'Interesses',
  estilo_de_vida: 'Estilo de vida', fotos: 'Fotos', signo: 'Signo', intencao: 'Busca no app', tom: 'Tom', ganchos: 'Ganchos', evitar: 'Evitar',
  voz: 'Voz', pontos_em_comum: 'Pontos em comum', assuntos: 'Assuntos', abordagem: 'Abordagem', limites: 'Limites',
}

const JUDGE_LABELS: Record<string, string> = {
  leitura_seca: 'A real', intencao_declarada: 'Intenção declarada', evidencia: 'Evidência', compatibilidade: 'Compatibilidade (0-10)',
  vale_investir: 'Vale investir?', risco_de_enrolacao: 'Risco de enrolação', sinais_de_enrolacao: 'Sinais de enrolação',
  melhor_abertura: 'Melhor abertura', ganchos: 'Ganchos',
}

const CONVERSATION_LABELS: Record<string, string> = {
  mode: 'Modo atual', resumo: 'Momento', intencao: 'Intenção mostrada', intencao_evidencia: 'Evidência', clima: 'Clima',
  reciprocidade: 'Reciprocidade', fase: 'Fase', pergunta_pendente: 'Pergunta dela sem resposta', convite_pendente: 'Convite seu sem resposta',
  fatos_do_match: 'O que ela já contou', assuntos_encerrados: 'Assuntos encerrados', objetivo_proximo: 'Próximo objetivo',
}

function readable(key: string, value: unknown) {
  if (typeof value !== 'string') return value
  if (key === 'vale_investir') return VERDICT_LABEL[value] ?? value
  if (key === 'mode') return MODE_LABEL[value] ?? value
  if (key === 'intencao' || key === 'intencao_declarada') return INTENT_LABEL[value] ?? value
  return value
}

function Value({ value }: { value: unknown }) {
  if (value == null || value === '') return <p className="real-muted">—</p>
  if (Array.isArray(value)) {
    if (!value.length) return <p className="real-muted">—</p>
    return <ul>{value.map((item, i) => {
      if (typeof item !== 'object' || !item) return <li key={i}>{String(item)}</li>
      // Ex.: padrão → leitura (confiança); traço → evidência (confiança).
      const { confianca, ...rest } = item as Record<string, unknown>
      return <li key={i}>{Object.values(rest).map(String).join(' → ')}{confianca != null && <em> ({String(confianca)})</em>}</li>
    })}</ul>
  }
  return <p>{String(value)}</p>
}

function Fields({ data, labels = ANALYSIS_LABELS }: { data: Record<string, unknown>; labels?: Record<string, string> }) {
  const keys = Object.keys(labels).filter(k => k in data)
  return <dl className="agent-fields">{keys.map(k => <div key={k}><dt>{labels[k]}</dt><dd><Value value={readable(k, data[k])} /></dd></div>)}</dl>
}

function Score({ person }: { person: PersonSummary }) {
  if (person.score == null) return null
  const tone = person.score >= 7 ? 'high' : person.score <= 3 ? 'low' : ''
  return <b className={`agent-score ${tone}`} title={person.verdict ? VERDICT_LABEL[person.verdict] ?? person.verdict : undefined}>{person.score}<small>/10</small></b>
}

function generationLabel(v: { provider: string | null; model: string | null; effort: string | null }) {
  const provider = PROVIDER_LABEL[v.provider ?? 'ollama'] ?? v.provider ?? 'Ollama'
  const model = v.model ?? (v.provider === 'chatgpt_browser' ? 'padrão do plano' : 'padrão')
  return [provider, model, v.effort && `raciocínio ${EFFORT_LABEL[v.effort] ?? v.effort}`].filter(Boolean).join(' · ')
}

/** Rótulo da estratégia, só quando ela usa outro modelo que o das respostas. */
function personaLabel(stages: Partial<Record<StageId, StageChoice>> | null | undefined, draft: string) {
  const persona = stages?.persona
  if (!persona) return null
  const label = generationLabel(persona)
  return label === draft ? null : label
}

function RegenTab({ token, revision, pending, onDecided }: { token: string; revision: number; pending: Draft[] | null; onDecided: () => void }) {
  const [local, setLocal] = useState(0)
  const settings = useLoad<AgentSettings>('agent/settings', token, revision + local)
  const people = useLoad<PersonSummary[]>('agent/people', token, revision + local)
  const [queue, setQueue] = useState<RegenRequest[]>([])
  const [selected, setSelected] = useState<string[]>([])
  const [scope, setScope] = useState<RegenScope>('draft')
  const [target, setTarget] = useState<RegenTarget>('preview')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [note, setNote] = useState<string | null>(null)
  const [open, setOpen] = useState<PersonSummary | null>(null)
  const [finished, setFinished] = useState(0)
  const queueCount = useRef(0)

  async function loadQueue() {
    try {
      const next = await request<RegenRequest[]>('agent/regenerate', token)
      // Algum pedido saiu da fila: recarrega versões e rascunhos.
      if (next.length < queueCount.current) { setFinished(v => v + 1); onDecided() }
      queueCount.current = next.length
      setQueue(next)
    } catch { /* a aba mostra o erro das ações */ }
  }
  useEffect(() => { void loadQueue() }, [token])
  useEffect(() => {
    if (!queue.length) return
    const timer = window.setInterval(() => { void loadQueue() }, 3000)
    return () => window.clearInterval(timer)
  }, [queue.length])

  async function regenerate(ids: string[], chosenScope = scope, chosenTarget = target) {
    setBusy(true); setError(null); setNote(null)
    try {
      await requestRegen(token, ids, chosenScope, chosenTarget)
      setSelected(old => old.filter(id => !ids.includes(id)))
      setNote(`${ids.length === 1 ? 'Pedido enviado' : `${ids.length} pedidos enviados`}: ${SCOPE_LABEL[chosenScope]}, ${TARGET_LABEL[chosenTarget]}. Acompanhe no indicador do topo.`)
      await loadQueue()
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Não foi possível pedir a regeração.')
    } finally { setBusy(false) }
  }
  async function cancel(id: string) {
    try { await del('agent/regenerate/' + encodeURIComponent(id), token) } catch { /* já começou */ }
    pokeActivity()
    await loadQueue()
  }

  if (people.error || settings.error) return <><Problem error={(people.error ?? settings.error)!} /><button className="outline-button real-more" onClick={() => setLocal(v => v + 1)}>Tentar novamente</button></>
  if (!people.data || !settings.data) return <Loading />
  const list = people.data
  const queuedFor = (id: string) => queue.find(r => r.person_id === id)
  const draftFor = (id: string) => pending?.find(d => d.person_id === id) ?? null
  const toggle = (id: string) => setSelected(old => old.includes(id) ? old.filter(x => x !== id) : [...old, id])
  const all = list.length > 0 && selected.length === list.length
  const draftLabel = generationLabel(effectiveStage(settings.data, 'draft'))
  const chosen = SCOPES.find(s => s.id === scope)!
  const summary = `${SCOPE_LABEL[scope]} · ${TARGET_LABEL[target]}`

  return <div className="agent-regen">
    <section className="agent-regen-options" aria-labelledby="regen-scope-title">
      <h3 id="regen-scope-title" className="agent-regen-step"><b>1</b>O que refazer</h3>
      <div className="agent-scope-list" role="radiogroup" aria-labelledby="regen-scope-title">{SCOPES.map(item => <label key={item.id} className={`agent-scope ${scope === item.id ? 'on' : ''}`}>
        <input type="radio" name="regen-scope" value={item.id} checked={scope === item.id} onChange={() => setScope(item.id)} />
        <span><strong>{item.title}</strong><small>{item.hint}</small></span>
        <em>{item.cost}</em>
      </label>)}</div>

      <h3 id="regen-target-title" className="agent-regen-step"><b>2</b>O que fazer com o resultado</h3>
      <div className="agent-target-list" role="radiogroup" aria-labelledby="regen-target-title">
        <label className={`agent-scope ${target === 'preview' ? 'on' : ''}`}><input type="radio" name="regen-target" checked={target === 'preview'} onChange={() => setTarget('preview')} /><span><strong>Prévia para comparar</strong><small>Fica nas versões da pessoa, ao lado das anteriores. Não vai para aprovação e nunca é enviada. Dá para usar no rascunho depois.</small></span></label>
        <label className={`agent-scope ${target === 'draft' ? 'on' : ''}`}><input type="radio" name="regen-target" checked={target === 'draft'} onChange={() => setTarget('draft')} /><span><strong>Novo rascunho para aprovar</strong><small>Substitui o rascunho pendente da pessoa e espera a sua aprovação, mesmo no modo automático.</small></span></label>
      </div>
      <p className="agent-regen-model">Modelo das respostas: <strong>{draftLabel}</strong>. Troque na aba Modelo. Usa as mensagens do último rascunho de cada pessoa; o agente precisa estar rodando.</p>
    </section>

    <h3 id="regen-people-title" className="agent-regen-step"><b>3</b>Para quem</h3>
    {queue.length > 0 && <div className="agent-regen-queue" role="status">
      <strong>{queue.length} pedido{queue.length === 1 ? '' : 's'} na fila</strong>
      {queue.map(r => <span key={r.request_id}>{list.find(p => p.person_id === r.person_id)?.name ?? 'Pessoa'} · {scopeOf(r) ? SCOPE_LABEL[scopeOf(r)!] : 'padrão'} · {TARGET_LABEL[r.target ?? 'preview']} · {r.state === 'running' ? 'gerando…' : 'na fila'}
        {r.state === 'queued' && <button type="button" onClick={() => cancel(r.request_id)} aria-label="Cancelar pedido">Cancelar</button>}</span>)}
    </div>}
    {!list.length && <div className="real-empty"><Icon name="person" size={32} /><p>Ninguém analisado ainda. A regeração usa as conversas que já viraram rascunho.</p></div>}
    {list.length > 0 && <>
      <label className="agent-regen-all"><input type="checkbox" checked={all} onChange={() => setSelected(all ? [] : list.map(p => p.person_id))} /> Selecionar todos</label>
      <div className="agent-people" aria-labelledby="regen-people-title">{list.map(person => {
        const queued = queuedFor(person.person_id)
        const draft = draftFor(person.person_id)
        const name = person.name || 'pessoa'
        return <div key={person.person_id} className={`agent-regen-row ${selected.includes(person.person_id) ? 'on' : ''}`}>
          <input type="checkbox" aria-label={`Selecionar ${name}`} checked={selected.includes(person.person_id)} onChange={() => toggle(person.person_id)} />
          <span className="avatar medium"><RemoteImage url={person.photo_url} label={`Foto de ${name}`} /></span>
          <span className="agent-regen-person">
            <strong>{person.name || 'Sem nome'}</strong>
            <small>{draft ? <>Rascunho pendente: “{draft.text || 'sem texto'}”</> : person.summary || 'Sem rascunho pendente'}</small>
            <em>{queued ? `${TARGET_LABEL[queued.target ?? 'preview']} ${queued.state === 'running' ? 'sendo gerado…' : 'na fila'}` : `atualizado ${ago(person.updated_at)}`}</em>
          </span>
          <span className="agent-regen-actions">
            <button type="button" className="outline-button" onClick={() => setOpen(person)} aria-label={`Versões de ${name}`}>Versões</button>
            <button type="button" className="agent-send" disabled={busy || !!queued} onClick={() => regenerate([person.person_id])} aria-label={`Regerar ${name}: ${summary}`}>Regerar</button>
          </span>
        </div>
      })}</div>
    </>}
    {error && <p className="agent-save-note error" role="alert">{error}</p>}
    {note && <p className="agent-save-note ok" role="status">{note}</p>}
    {list.length > 0 && <div className="agent-regen-bar">
      <span><strong>{selected.length ? `${selected.length} selecionada${selected.length === 1 ? '' : 's'}` : 'Ninguém selecionado'}</strong><small>{chosen.title} · {target === 'preview' ? 'prévia' : 'novo rascunho'} · {chosen.cost}{selected.length > 1 ? ' por pessoa' : ''}</small></span>
      <button type="button" className="primary-button" disabled={busy || !selected.length} onClick={() => regenerate(selected)}>{busy ? 'Pedindo…' : 'Regerar selecionados'}</button>
    </div>}
    {open && <VersionsModal token={token} person={open} refresh={finished} queued={!!queuedFor(open.person_id)} busy={busy} summary={summary}
      pendingDraft={draftFor(open.person_id)} onReplaced={onDecided}
      onRegenerate={() => regenerate([open.person_id])} onClose={() => { setOpen(null); setLocal(v => v + 1) }} />}
  </div>
}

function VersionsModal({ token, person, refresh, queued, busy, summary, pendingDraft, onReplaced, onRegenerate, onClose }: {
  token: string; person: PersonSummary; refresh: number; queued: boolean; busy: boolean; summary: string
  pendingDraft: Draft | null; onReplaced: () => void; onRegenerate: () => void; onClose: () => void
}) {
  const [versions, setVersions] = useState<Version[] | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [clearing, setClearing] = useState(false)
  const [used, setUsed] = useState<string | null>(null)
  const path = `agent/people/${encodeURIComponent(person.person_id)}/versions`
  useEffect(() => {
    request<Version[]>(path, token).then(setVersions).catch(reason => setError(reason instanceof Error ? reason.message : 'Falha ao carregar.'))
  }, [path, token, refresh])
  async function clear() {
    if (clearing) return
    setClearing(true); setError(null)
    try { await del(path, token); setVersions([]) }
    catch (reason) { setError(reason instanceof Error ? reason.message : 'Não foi possível limpar o histórico.') }
    finally { setClearing(false) }
  }
  async function use(version: Version) {
    if (!pendingDraft || !version.text) return
    setError(null)
    try {
      await post('drafts/replace', token, { person_id: person.person_id, draft_id: pendingDraft.draft_id, version_id: version.version_id, text: version.text, why: version.why ?? undefined, mode: version.mode ?? undefined })
      setUsed(version.version_id); onReplaced(); pokeActivity()
    } catch (reason) { setError(reason instanceof Error ? reason.message : 'Não foi possível usar esta versão.') }
  }
  const current = pendingDraft?.text?.trim()
  return <Modal title={`Versões · ${person.name ?? 'pessoa'}`} onClose={onClose} className="agent-versions-modal">
    {pendingDraft && <p className="agent-versions-pending"><strong>Rascunho pendente:</strong> “{pendingDraft.text || 'sem texto'}”</p>}
    <div className="agent-versions-actions">
      <button type="button" className="primary-button" disabled={busy || queued} onClick={onRegenerate}>{queued ? 'Pedido na fila…' : `Regerar: ${summary}`}</button>
      {!!versions?.length && <button type="button" className="outline-button" disabled={clearing} onClick={clear}>{clearing ? 'Limpando…' : 'Limpar histórico'}</button>}
    </div>
    {error && <p className="agent-save-note error" role="alert">{error}</p>}
    {!versions && !error && <Loading />}
    {versions?.length === 0 && <p className="real-muted">Nenhuma versão registrada ainda. As próximas gerações desta pessoa aparecem aqui.</p>}
    <div className="agent-versions">{versions?.map(v => {
      const isCurrent = !!current && v.text?.trim() === current
      const regen = scopeOf(v)
      return <article key={v.version_id} className={`agent-version ${v.error ? 'failed' : ''}`}>
        <header>
          <span className={`agent-version-kind ${v.kind}`}>{v.kind === 'draft' ? 'Rascunho' : 'Prévia'}</span>
          <strong>{generationLabel(v)}</strong>
          <small>{ago(v.created_at)}{v.duration_ms != null ? ` · ${(v.duration_ms / 1000).toFixed(1)} s` : ''}</small>
          {regen && <small className="agent-version-stage">Refeito: {SCOPE_LABEL[regen]}</small>}
          {personaLabel(v.stages, generationLabel(v)) && <small className="agent-version-stage">Estratégia: {personaLabel(v.stages, generationLabel(v))}</small>}
        </header>
        {v.mode && <div className="agent-reading"><span className={`agent-chip mode-${v.mode}`} title={v.mode_reason ?? undefined}>{MODE_LABEL[v.mode] ?? v.mode}</span></div>}
        {v.error ? <p className="agent-error">Falhou: {v.error}</p> : <p className="agent-version-text">{v.text || <em>(sem texto)</em>}</p>}
        {!!v.authorized_answers?.length && <p className="agent-why"><strong>Orientações usadas:</strong> {v.authorized_answers.map(a => a.title).join(' · ')}</p>}
        {v.why && <p className="agent-why"><strong>Por quê:</strong> {v.why}</p>}
        {v.flag && v.flag !== 'ok' && <p className="agent-flag"><Icon name="info" size={14} />{v.reason || v.flag}</p>}
        {(v.persona || v.approach || v.voice) && <details><summary>Estratégia usada</summary>
          <dl className="agent-fields">{v.persona && <div><dt>Resumo</dt><dd>{v.persona}</dd></div>}{v.approach && <div><dt>Abordagem</dt><dd>{v.approach}</dd></div>}{v.voice && <div><dt>Voz</dt><dd>{v.voice}</dd></div>}</dl>
        </details>}
        {pendingDraft && v.text && !v.error && <div className="agent-version-use">{isCurrent || used === v.version_id
          ? <span className="agent-chip verdict-sim">No rascunho pendente</span>
          : <button type="button" className="outline-button" onClick={() => use(v)}>Usar no rascunho</button>}</div>}
      </article>
    })}</div>
  </Modal>
}

function PeopleTab({ token, revision }: { token: string; revision: number }) {
  const [local, setLocal] = useState(0)
  const [order, setOrder] = useState<'recent' | 'score'>('recent')
  const people = useLoad<PersonSummary[]>(order === 'score' ? 'agent/people?order=score' : 'agent/people', token, revision + local)
  const [open, setOpen] = useState<PersonSummary | null>(null)
  if (people.error) return <Problem error={people.error} />
  if (!people.data) return <Loading />
  return <>
    <p className="real-list-note">Cada pessoa com quem o agente conversou: o que o juiz achou, a leitura da conversa e a estratégia. A nota do juiz também decide quem é respondido primeiro quando várias conversas chegam juntas. Apagar faz o agente refazer tudo na próxima mensagem dela.</p>
    <div className="agent-people-order" role="group" aria-label="Ordenar pessoas">
      <button type="button" className={order === 'recent' ? 'on' : ''} aria-pressed={order === 'recent'} onClick={() => setOrder('recent')}>Mais recentes</button>
      <button type="button" className={order === 'score' ? 'on' : ''} aria-pressed={order === 'score'} onClick={() => setOrder('score')}>Maior nota do juiz</button>
    </div>
    {!people.data.length && <div className="real-empty"><Icon name="person" size={32} /><p>Ninguém analisado ainda.</p></div>}
    <div className="agent-people">{people.data.map(person => <button key={person.person_id} className="agent-person" onClick={() => setOpen(person)}>
      <span className="avatar medium"><RemoteImage url={person.photo_url} label={`Foto de ${person.name ?? 'pessoa'}`} /></span>
      <span><strong>{person.name || 'Sem nome'}</strong><small>{person.summary || 'Sem estratégia registrada'}</small><em>{ago(person.updated_at)}{person.intent ? ` · busca ${INTENT_LABEL[person.intent] ?? person.intent}` : ''}{person.verdict ? ` · ${VERDICT_LABEL[person.verdict] ?? person.verdict}` : ''}{person.model ? ` · ${person.model}` : ''}</em></span>
      <Score person={person} />
    </button>)}</div>
    {open && <PersonModal token={token} person={open} onClose={() => setOpen(null)} onForgotten={() => { setOpen(null); setLocal(v => v + 1) }} />}
  </>
}

function PersonModal({ token, person, onClose, onForgotten }: { token: string; person: PersonSummary; onClose: () => void; onForgotten: () => void }) {
  const detail = useLoad<PersonDetail>(`agent/people/${encodeURIComponent(person.person_id)}`, token, 0)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  async function forget() {
    setBusy(true); setError(null)
    try { await del(`agent/people/${encodeURIComponent(person.person_id)}`, token); onForgotten() } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Não foi possível apagar.'); setBusy(false)
    }
  }
  return <Modal title={person.name || 'Pessoa analisada'} onClose={onClose} className="agent-person-modal">
    {detail.error && <Problem error={detail.error} />}
    {detail.loading && !detail.data && <Loading />}
    {detail.data && <>
      <h3 className="agent-section-title">Juiz</h3>
      {detail.data.judge ? <Fields data={detail.data.judge} labels={JUDGE_LABELS} /> : <p className="real-muted">Ainda não julgada.</p>}
      <h3 className="agent-section-title">Conversa</h3>
      {detail.data.conversation ? <Fields data={detail.data.conversation} labels={CONVERSATION_LABELS} /> : <p className="real-muted">Ainda não lida.</p>}
      <h3 className="agent-section-title">Estratégia</h3>
      {detail.data.persona ? <Fields data={detail.data.persona} /> : <p className="real-muted">Ainda não gerada.</p>}
      <h3 className="agent-section-title">Leitura do perfil</h3>
      {detail.data.analysis ? <Fields data={detail.data.analysis} /> : <p className="real-muted">Ainda não gerada.</p>}
    </>}
    {error && <p className="agent-error" role="alert">{error}</p>}
    <button className="outline-button agent-forget" disabled={busy} onClick={forget}>{busy ? 'Apagando…' : 'Apagar análise (refazer na próxima mensagem)'}</button>
  </Modal>
}
