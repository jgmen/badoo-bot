// Atividade do agente: indicador na barra do topo (em todas as telas), painel
// com o que está rodando, a fila e as últimas tarefas, e avisos quando algo
// termina. Consulta GET agent/activity: rápido enquanto há trabalho, devagar
// quando ocioso, e na hora quando o usuário pede algo (pokeActivity()).
import { useEffect, useRef, useState } from 'react'
import { Icon } from '../components/Icon'
import { Modal } from '../components/Modal'
import { ApiError, request } from './api'
import { ACTIVITY_EVENT, ago, type Activity, type ActivityTask } from './agent'

const BUSY_POLL = 2500
const IDLE_POLL = 10000
const TOAST_MS = 7000

const KIND_LABEL: Record<ActivityTask['kind'], string> = {
  job: 'Rascunho',
  preview: 'Prévia',
  decision: 'Envio',
}
// Etapas mostradas por tipo de tarefa (agent/graph.py).
const STEPS: Record<ActivityTask['kind'], string[]> = {
  job: ['load_context', 'build_persona', 'describe_images', 'read_conversation', 'write_draft', 'publish'],
  preview: ['load_context', 'build_persona', 'describe_images', 'read_conversation', 'write_draft', 'record_preview'],
  decision: ['deliver'],
}
const OUTCOME: Record<string, { label: string; tone: 'ok' | 'warn' | 'bad' | 'muted' }> = {
  draft: { label: 'Rascunho pronto', tone: 'ok' },
  attention: { label: 'Rascunho pede você', tone: 'warn' },
  skip: { label: 'Sem resposta sugerida', tone: 'muted' },
  preview: { label: 'Prévia pronta', tone: 'ok' },
  sent: { label: 'Mensagem enviada', tone: 'ok' },
  sending: { label: 'Enviando', tone: 'ok' },
  rejected: { label: 'Rascunho descartado', tone: 'muted' },
  superseded: { label: 'Já respondida, não enviada', tone: 'muted' },
  failed: { label: 'Falhou', tone: 'bad' },
  done: { label: 'Concluída', tone: 'muted' },
}

function outcomeOf(task: ActivityTask) {
  return OUTCOME[task.outcome ?? 'done'] ?? { label: task.outcome ?? 'Concluída', tone: 'muted' as const }
}

function seconds(ms: number) {
  const total = Math.max(0, Math.round(ms / 1000))
  return total < 60 ? `${total} s` : `${Math.floor(total / 60)} min ${String(total % 60).padStart(2, '0')} s`
}

function busyWith(activity: Activity | null) {
  return !!activity && (!!activity.current || activity.queue.length > 0 || activity.sweep.state === 'running')
}

function pillText(activity: Activity) {
  const { current, queue, agent, sweep } = activity
  const waiting = queue.length ? ` · ${queue.length} na fila` : ''
  if (!agent.online) return queue.length ? `Agente parado · ${queue.length} na fila` : 'Agente parado'
  if (current) {
    const verb = current.kind === 'preview' ? 'Prévia' : current.kind === 'decision' ? 'Enviando' : 'Respondendo'
    return `${verb}: ${current.name || 'conversa'}${waiting}`
  }
  if (sweep.state === 'running') return `Buscando conversas… ${sweep.checked} conferidas`
  if (queue.length) return `${queue.length} na fila`
  return 'Agente pronto'
}

type Toast = { id: string; text: string; tone: string }

export function AgentActivity({ token, onOpenAgent, onFinished }: {
  token: string
  onOpenAgent: () => void
  onFinished: () => void
}) {
  const [activity, setActivity] = useState<Activity | null>(null)
  const [hidden, setHidden] = useState(false)
  const [open, setOpen] = useState(false)
  const [toasts, setToasts] = useState<Toast[]>([])
  const [, setTick] = useState(0)
  const seen = useRef<number | null>(null)
  const timer = useRef<number | undefined>(undefined)
  const finished = useRef(onFinished)
  finished.current = onFinished

  useEffect(() => {
    let stopped = false
    async function load() {
      window.clearTimeout(timer.current)
      try {
        const next = await request<Activity>('agent/activity', token)
        if (stopped) return
        setActivity(next); setHidden(false)
        // Tarefas concluídas desde a última consulta viram aviso.
        const newest = next.recent[0]?.finished_at ?? 0
        if (seen.current === null) seen.current = newest
        else if (newest > seen.current) {
          const fresh = next.recent.filter(task => (task.finished_at ?? 0) > seen.current!)
          seen.current = newest
          setToasts(old => [...fresh.reverse().map(task => ({
            id: `${task.person_id}-${task.finished_at}`,
            text: `${outcomeOf(task).label} · ${task.name || 'conversa'}${task.outcome === 'failed' && task.detail ? ` (${task.detail})` : ''}`,
            tone: outcomeOf(task).tone,
          })), ...old].slice(0, 3))
          finished.current()
        }
        timer.current = window.setTimeout(load, busyWith(next) ? BUSY_POLL : IDLE_POLL)
      } catch (error) {
        if (stopped) return
        // Sem Redis o agente não existe: o indicador some.
        if (error instanceof ApiError && error.code === 'AGENT_REQUIRES_REDIS') { setHidden(true); return }
        timer.current = window.setTimeout(load, IDLE_POLL)
      }
    }
    void load()
    const poke = () => { void load() }
    window.addEventListener(ACTIVITY_EVENT, poke)
    return () => { stopped = true; window.clearTimeout(timer.current); window.removeEventListener(ACTIVITY_EVENT, poke) }
  }, [token])

  // Avisos somem sozinhos.
  useEffect(() => {
    if (!toasts.length) return
    const id = window.setTimeout(() => setToasts(old => old.slice(0, -1)), TOAST_MS)
    return () => window.clearTimeout(id)
  }, [toasts])

  // Tempo decorrido da tarefa atual no painel.
  useEffect(() => {
    if (!open || !activity?.current) return
    const id = window.setInterval(() => setTick(value => value + 1), 1000)
    return () => window.clearInterval(id)
  }, [open, activity?.current])

  if (hidden || !activity) return null
  const busy = busyWith(activity)
  const state = !activity.agent.online ? 'offline' : busy ? 'busy' : 'idle'
  return <>
    <button type="button" className={`agent-activity-pill ${state}`} aria-haspopup="dialog" aria-label={`Atividade do agente: ${pillText(activity)}`} onClick={() => setOpen(true)}>
      {state === 'busy' ? <span className="agent-activity-spinner" aria-hidden="true" /> : <i aria-hidden="true" />}
      <span>{pillText(activity)}</span>
    </button>
    <div className="agent-toasts" aria-live="polite">{toasts.map(toast => <button type="button" key={toast.id} className={`agent-toast ${toast.tone}`} onClick={() => { setToasts(old => old.filter(t => t.id !== toast.id)); setOpen(true) }}>
      <Icon name={toast.tone === 'bad' ? 'info' : 'check'} size={16} /><span>{toast.text}</span>
    </button>)}</div>
    {open && <ActivityPanel activity={activity} onClose={() => setOpen(false)} onOpenAgent={() => { setOpen(false); onOpenAgent() }} />}
  </>
}

function ActivityPanel({ activity, onClose, onOpenAgent }: { activity: Activity; onClose: () => void; onOpenAgent: () => void }) {
  const { agent, current, queue, sweep, recent } = activity
  const model = [agent.provider === 'chatgpt_browser' ? 'ChatGPT' : agent.provider === 'ollama' ? 'Ollama' : agent.provider, agent.model].filter(Boolean).join(' · ')
  return <Modal title="Atividade do agente" onClose={onClose} className="agent-activity-modal">
    <p className={`agent-activity-status ${agent.online ? 'on' : 'off'}`}>
      <i aria-hidden="true" />
      {agent.online
        ? <span><strong>Agente rodando</strong>{model && ` · ${model}`}{agent.review_mode === 'auto' ? ' · envio automático' : ' · aprovação manual'}</span>
        : <span><strong>Agente parado.</strong> {queue.length ? 'O que está na fila só anda com ele rodando: ' : 'Para gerar rascunhos, '}rode <code>make agent</code>.{agent.heartbeat_at ? ` Último sinal ${ago(agent.heartbeat_at)}.` : ''}</span>}
    </p>

    <h3 className="agent-section-title">Agora</h3>
    {current ? <CurrentTask task={current} labels={activity.stages} /> : <p className="real-muted">{agent.online ? 'Nada em andamento.' : '—'}</p>}

    {sweep.state === 'running' && <p className="agent-activity-sweep"><span className="agent-activity-spinner" aria-hidden="true" />Buscando matches e conversas sem resposta: {sweep.checked} conferidas, {sweep.openers} aberturas, {sweep.replies} sem resposta.</p>}

    <h3 className="agent-section-title">Na fila {queue.length > 0 && <small>{queue.length}</small>}</h3>
    {queue.length ? <ul className="agent-activity-list">{queue.map(item => <li key={`${item.kind}-${item.person_id}`}>
      <strong>{item.name || 'Conversa'}</strong>
      <span>{item.kind === 'preview'
        ? `Prévia${item.fresh ? ' do zero' : ''} · ${item.state === 'running' ? 'gerando' : 'na fila'}`
        : `${item.messages ? `${item.messages} mensagem${item.messages === 1 ? '' : 's'}` : 'abrir conversa'} · ${item.state === 'processing' ? 'em processamento' : item.state === 'ready' ? 'pronta' : `esperando mais mensagens até ${new Intl.DateTimeFormat('pt-BR', { hour: '2-digit', minute: '2-digit', second: '2-digit' }).format(item.ready_at ?? 0)}`}${item.attempts && item.attempts > 1 ? ` · tentativa ${item.attempts}` : ''}`}</span>
    </li>)}</ul> : <p className="real-muted">Fila vazia.</p>}

    <h3 className="agent-section-title">Recentes</h3>
    {recent.length ? <ul className="agent-activity-list">{recent.map(task => {
      const outcome = outcomeOf(task)
      return <li key={`${task.person_id}-${task.finished_at}`}>
        <strong>{task.name || 'Conversa'}</strong>
        <span><b className={`agent-outcome ${outcome.tone}`}>{outcome.label}</b> · {KIND_LABEL[task.kind]}{task.duration_ms != null ? ` em ${seconds(task.duration_ms)}` : ''} · {ago(task.finished_at ?? task.started_at)}{task.detail && task.outcome !== 'draft' ? ` · ${task.detail}` : ''}</span>
      </li>
    })}</ul> : <p className="real-muted">Nenhuma tarefa concluída ainda.</p>}

    {activity.drafts_pending > 0 && <button type="button" className="primary-button agent-activity-open" onClick={onOpenAgent}>Ver {activity.drafts_pending} rascunho{activity.drafts_pending === 1 ? '' : 's'} esperando você</button>}
  </Modal>
}

function CurrentTask({ task, labels }: { task: ActivityTask; labels: Record<string, string> }) {
  const steps = STEPS[task.kind]
  const index = task.stage ? steps.indexOf(task.stage) : -1
  return <div className="agent-activity-current">
    <header>
      <span className="agent-activity-spinner" aria-hidden="true" />
      <strong>{task.name || 'Conversa'}</strong>
      <small>{KIND_LABEL[task.kind]}{task.kind === 'job' && task.messages === 0 ? ' · abrir conversa' : ''}{task.kind === 'preview' && task.fresh ? ' do zero' : ''} · {seconds(Date.now() - task.started_at)}</small>
    </header>
    <ol className="agent-activity-steps">{steps.map((step, i) => <li key={step} className={i < index ? 'done' : i === index ? 'now' : ''} aria-current={i === index ? 'step' : undefined}>
      {labels[step] ?? step}{i === index && task.stage_at ? <small> · {seconds(Date.now() - task.stage_at)}</small> : null}
    </li>)}</ol>
    {task.stage && index === -1 && <p className="real-muted">{task.stage_label ?? task.stage}</p>}
  </div>
}
