import { useEffect, useRef, useState } from 'react'
import { Icon } from '../components/Icon'
import { Modal } from '../components/Modal'
import { del, post, put, request } from './api'
import { RemoteImage } from './PhotoGallery'
import { DraftCard } from './DraftCard'
import { LoadingState } from '../components/LoadingState'
import { readCache, sameData, writeCache } from './cache'
import { query } from './query'
import {
  ago, isRedisMissing, STATUS_LABEL,
  EFFORT_LABEL, PROVIDER_LABEL, STAGES, effectiveStage, sameStages,
  type AgentSettings, type StageChoice, type StageId, type ChatGptModel, type ChatGptStatus, type Draft, type LocalModel, type PersonDetail, type PersonSummary, type PromptItem, type RegenRequest, type Version,
} from './agent'

type Tab = 'drafts' | 'review' | 'model' | 'regen' | 'prompts' | 'people'
const TABS: { id: Tab; label: string }[] = [
  { id: 'drafts', label: 'Rascunhos' },
  { id: 'review', label: 'Revisão' },
  { id: 'model', label: 'Modelo' },
  { id: 'regen', label: 'Regerar' },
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
    {tab === 'regen' && <RegenTab token={token} revision={revision} />}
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

function SettingsTab({ token, revision, section }: { token: string; revision: number; section: 'review' | 'model' }) {
  const settings = useLoad<AgentSettings>('agent/settings', token, revision)
  const [form, setForm] = useState<AgentSettings | null>(null)
  const needsOllama = !!form && (form.provider === 'ollama' || Object.values(form.stages).some(s => s?.provider === 'ollama'))
  const models = useLoad<LocalModel[]>(section === 'model' && needsOllama ? 'agent/models' : null, token, revision)
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState<{ kind: 'ok' | 'error'; text: string } | null>(null)
  useEffect(() => { if (settings.data) setForm(settings.data) }, [settings.data])

  async function save(changes: Partial<AgentSettings>) {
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

  const changed = settings.data && ((['provider', 'model', 'vision_model', 'chatgpt_model', 'chatgpt_vision_model', 'chatgpt_effort'] as const).some(k => form[k] !== settings.data![k]) || !sameStages(form.stages, settings.data.stages))
  const known = (name: string) => list.some(m => m.name === name)
  const providerSelect = <label><span>Provedor padrão</span><select aria-label="Provedor" value={form.provider} onChange={e => setForm({ ...form, provider: e.target.value })}>
    {form.providers.map(p => <option key={p.id} value={p.id} disabled={!p.available}>{p.label}{p.available ? '' : p.id === 'chatgpt_browser' ? ' (instale o Codex CLI)' : ' (indisponível)'}</option>)}
  </select></label>
  // Todas as etapas vão juntas: null volta a etapa ao padrão.
  const stages = Object.fromEntries(STAGES.map(({ id }) => [id, form.stages[id] ?? null]))
  const stagesPanel = <StagesPanel token={token} form={form} setForm={setForm} ollama={models.data} ollamaError={models.error} />
  if (form.provider === 'chatgpt_browser') return <div className="agent-form">
    {providerSelect}
    <ChatGptPanel token={token} form={form} setForm={setForm} />
    {stagesPanel}
    {status}
    <button className="primary-button" disabled={saving || !changed} onClick={() => save({ provider: form.provider, chatgpt_model: form.chatgpt_model ?? '', chatgpt_vision_model: form.chatgpt_vision_model ?? '', chatgpt_effort: form.chatgpt_effort ?? '', stages } as unknown as Partial<AgentSettings>)}>{saving ? 'Salvando…' : 'Salvar'}</button>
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
    <button className="primary-button" disabled={saving || !changed} onClick={() => save({ provider: form.provider, model: form.model, vision_model: form.vision_model, stages } as unknown as Partial<AgentSettings>)}>{saving ? 'Salvando…' : 'Salvar'}</button>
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
              {choice.model && chatgpt && !chatgptList.some(m => m.id === choice.model) && <option value={choice.model}>{choice.model} (indisponível)</option>}
              {chatgptList.map(m => <option key={m.id} value={m.id}>{m.label}</option>)}
            </select></label>
            <label><span>Raciocínio</span><select aria-label={`Raciocínio: ${stage.title}`} value={choice.effort ?? ''} disabled={!chatgpt} onChange={e => set(stage.id, { ...choice, effort: e.target.value || null })}>
              <option value="">Padrão do modelo{selected?.default_effort ? ` (${EFFORT_LABEL[selected.default_effort] ?? selected.default_effort})` : ''}</option>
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
    <p className="real-list-note">Os textos que guiam o agente. Mudanças valem no próximo job. Editar uma análise ou a estratégia refaz só o que depende dela, na próxima mensagem de cada pessoa.</p>
    <div className="agent-prompts">{prompts.data.map(item => <PromptEditor key={`${item.key}-${local}`} item={item} token={token} open={open === item.key} onToggle={() => setOpen(open === item.key ? null : item.key)} onSaved={() => setLocal(v => v + 1)} />)}</div>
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

function Fields({ data }: { data: Record<string, unknown> }) {
  const keys = Object.keys(ANALYSIS_LABELS).filter(k => k in data)
  return <dl className="agent-fields">{keys.map(k => <div key={k}><dt>{ANALYSIS_LABELS[k]}</dt><dd><Value value={data[k]} /></dd></div>)}</dl>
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

function RegenTab({ token, revision }: { token: string; revision: number }) {
  const [local, setLocal] = useState(0)
  const settings = useLoad<AgentSettings>('agent/settings', token, revision + local)
  const people = useLoad<PersonSummary[]>('agent/people', token, revision + local)
  const [pending, setPending] = useState<RegenRequest[]>([])
  const [selected, setSelected] = useState<string[]>([])
  const [fresh, setFresh] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [open, setOpen] = useState<PersonSummary | null>(null)
  const [finished, setFinished] = useState(0)
  const pendingCount = useRef(0)

  async function loadPending() {
    try {
      const next = await request<RegenRequest[]>('agent/regenerate', token)
      // Algum pedido saiu da fila: recarrega as versões abertas.
      if (next.length < pendingCount.current) setFinished(v => v + 1)
      pendingCount.current = next.length
      setPending(next)
    } catch { /* a aba mostra o erro das ações */ }
  }
  useEffect(() => { void loadPending() }, [token])
  useEffect(() => {
    if (!pending.length) return
    const timer = window.setInterval(() => { void loadPending() }, 3000)
    return () => window.clearInterval(timer)
  }, [pending.length])

  async function regenerate(ids: string[]) {
    setBusy(true); setError(null)
    try {
      await post<RegenRequest[]>('agent/regenerate', token, { person_ids: ids, fresh })
      setSelected([]); await loadPending()
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Não foi possível pedir a prévia.')
    } finally { setBusy(false) }
  }
  async function cancel(id: string) {
    try { await del('agent/regenerate/' + encodeURIComponent(id), token) } catch { /* já começou */ }
    await loadPending()
  }

  if (people.error || settings.error) return <><Problem error={(people.error ?? settings.error)!} /><button className="outline-button real-more" onClick={() => setLocal(v => v + 1)}>Tentar novamente</button></>
  if (!people.data || !settings.data) return <Loading />
  const list = people.data
  const queuedFor = (id: string) => pending.find(r => r.person_id === id)
  const toggle = (id: string) => setSelected(old => old.includes(id) ? old.filter(x => x !== id) : [...old, id])
  const all = list.length > 0 && selected.length === list.length
  const draftLabel = generationLabel(effectiveStage(settings.data, 'draft'))
  const strategyLabel = personaLabel({ persona: effectiveStage(settings.data, 'persona') }, draftLabel)

  return <div className="agent-regen">
    <div className="agent-regen-head">
      <p><strong>Gera de novo com o modelo atual</strong><span>{strategyLabel ? `Respostas: ${draftLabel} · Estratégia: ${strategyLabel}` : draftLabel}</span></p>
      <p className="real-muted">Cada prévia refaz o rascunho da última conversa da pessoa e guarda o resultado ao lado das versões anteriores para comparar. Prévias nunca vão para aprovação nem são enviadas, nem no modo automático. Troque o modelo na aba Modelo. O agente precisa estar rodando (<code>make agent</code>).</p>
      <label className="agent-regen-fresh"><input type="checkbox" checked={fresh} onChange={e => setFresh(e.target.checked)} /><span>Refazer a análise e a persona do zero<small>Sem isso, só é refeito o que mudou de modelo ou prompt.</small></span></label>
    </div>
    {error && <p className="agent-save-note error" role="alert">{error}</p>}
    {pending.length > 0 && <div className="agent-regen-queue" role="status">
      <strong>{pending.length} prévia{pending.length === 1 ? '' : 's'} na fila</strong>
      {pending.map(r => <span key={r.request_id}>{list.find(p => p.person_id === r.person_id)?.name ?? 'Pessoa'} · {r.state === 'running' ? 'gerando…' : 'na fila'}{r.fresh ? ' · do zero' : ''}
        {r.state === 'queued' && <button type="button" onClick={() => cancel(r.request_id)} aria-label="Cancelar prévia">Cancelar</button>}</span>)}
    </div>}
    {!list.length && <div className="real-empty"><Icon name="person" size={32} /><p>Ninguém analisado ainda. As prévias usam as conversas que já viraram rascunho.</p></div>}
    {list.length > 0 && <>
      <div className="agent-regen-bulk">
        <label><input type="checkbox" checked={all} onChange={() => setSelected(all ? [] : list.map(p => p.person_id))} /> Selecionar todos</label>
        <button type="button" className="primary-button" disabled={busy || !selected.length} onClick={() => regenerate(selected)}>{busy ? 'Pedindo…' : `Regerar selecionados (${selected.length})`}</button>
      </div>
      <div className="agent-people">{list.map(person => {
        const queued = queuedFor(person.person_id)
        return <div key={person.person_id} className="agent-regen-row">
          <input type="checkbox" aria-label={`Selecionar ${person.name ?? 'pessoa'}`} checked={selected.includes(person.person_id)} onChange={() => toggle(person.person_id)} />
          <button type="button" className="agent-person" onClick={() => setOpen(person)}>
            <span className="avatar medium"><RemoteImage url={person.photo_url} label={`Foto de ${person.name ?? 'pessoa'}`} /></span>
            <span><strong>{person.name || 'Sem nome'}</strong><small>{person.summary || 'Sem estratégia registrada'}</small><em>{queued ? (queued.state === 'running' ? 'gerando prévia…' : 'prévia na fila') : `ver versões · ${ago(person.updated_at)}`}</em></span>
          </button>
          <button type="button" className="outline-button" disabled={busy || !!queued} onClick={() => regenerate([person.person_id])}>Regerar</button>
        </div>
      })}</div>
    </>}
    {open && <VersionsModal token={token} person={open} refresh={finished} queued={!!queuedFor(open.person_id)} busy={busy}
      onRegenerate={() => regenerate([open.person_id])} onClose={() => { setOpen(null); setLocal(v => v + 1) }} />}
  </div>
}

function VersionsModal({ token, person, refresh, queued, busy, onRegenerate, onClose }: {
  token: string; person: PersonSummary; refresh: number; queued: boolean; busy: boolean; onRegenerate: () => void; onClose: () => void
}) {
  const [versions, setVersions] = useState<Version[] | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [clearing, setClearing] = useState(false)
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
  return <Modal title={`Versões · ${person.name ?? 'pessoa'}`} onClose={onClose} className="agent-versions-modal">
    <div className="agent-versions-actions">
      <button type="button" className="primary-button" disabled={busy || queued} onClick={onRegenerate}>{queued ? 'Prévia na fila…' : 'Regerar com o modelo atual'}</button>
      {!!versions?.length && <button type="button" className="outline-button" disabled={clearing} onClick={clear}>{clearing ? 'Limpando…' : 'Limpar histórico'}</button>}
    </div>
    {error && <p className="agent-save-note error" role="alert">{error}</p>}
    {!versions && !error && <Loading />}
    {versions?.length === 0 && <p className="real-muted">Nenhuma versão registrada ainda. As próximas gerações desta pessoa aparecem aqui.</p>}
    <div className="agent-versions">{versions?.map(v => <article key={v.version_id} className={`agent-version ${v.error ? 'failed' : ''}`}>
      <header>
        <span className={`agent-version-kind ${v.kind}`}>{v.kind === 'draft' ? 'Rascunho' : 'Prévia'}</span>
        <strong>{generationLabel(v)}</strong>
        <small>{ago(v.created_at)}{v.duration_ms != null ? ` · ${(v.duration_ms / 1000).toFixed(1)} s` : ''}</small>
        {personaLabel(v.stages, generationLabel(v)) && <small className="agent-version-stage">Estratégia: {personaLabel(v.stages, generationLabel(v))}</small>}
      </header>
      {v.error ? <p className="agent-error">Falhou: {v.error}</p> : <p className="agent-version-text">{v.text || <em>(sem texto)</em>}</p>}
      {v.flag && v.flag !== 'ok' && <p className="agent-flag"><Icon name="info" size={14} />{v.reason || v.flag}</p>}
      {(v.persona || v.approach || v.voice) && <details><summary>Estratégia usada</summary>
        <dl className="agent-fields">{v.persona && <div><dt>Resumo</dt><dd>{v.persona}</dd></div>}{v.approach && <div><dt>Abordagem</dt><dd>{v.approach}</dd></div>}{v.voice && <div><dt>Voz</dt><dd>{v.voice}</dd></div>}</dl>
      </details>}
    </article>)}</div>
  </Modal>
}

function PeopleTab({ token, revision }: { token: string; revision: number }) {
  const [local, setLocal] = useState(0)
  const people = useLoad<PersonSummary[]>('agent/people', token, revision + local)
  const [open, setOpen] = useState<PersonSummary | null>(null)
  if (people.error) return <Problem error={people.error} />
  if (!people.data) return <Loading />
  return <>
    <p className="real-list-note">Cada pessoa com quem o agente conversou: a leitura do perfil e a estratégia que ele usa. Apagar faz o agente refazer tudo na próxima mensagem dela.</p>
    {!people.data.length && <div className="real-empty"><Icon name="person" size={32} /><p>Ninguém analisado ainda.</p></div>}
    <div className="agent-people">{people.data.map(person => <button key={person.person_id} className="agent-person" onClick={() => setOpen(person)}>
      <span className="avatar medium"><RemoteImage url={person.photo_url} label={`Foto de ${person.name ?? 'pessoa'}`} /></span>
      <span><strong>{person.name || 'Sem nome'}</strong><small>{person.summary || 'Sem estratégia registrada'}</small><em>{ago(person.updated_at)}{person.model ? ` · ${person.model}` : ''}</em></span>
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
      <h3 className="agent-section-title">Estratégia</h3>
      {detail.data.persona ? <Fields data={detail.data.persona} /> : <p className="real-muted">Ainda não gerada.</p>}
      <h3 className="agent-section-title">Leitura do perfil</h3>
      {detail.data.analysis ? <Fields data={detail.data.analysis} /> : <p className="real-muted">Ainda não gerada.</p>}
    </>}
    {error && <p className="agent-error" role="alert">{error}</p>}
    <button className="outline-button agent-forget" disabled={busy} onClick={forget}>{busy ? 'Apagando…' : 'Apagar análise (refazer na próxima mensagem)'}</button>
  </Modal>
}
