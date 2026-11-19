// Tipos e chamadas do agente de conversa (rascunhos, configuração, prompts).
import { post, type ApiError } from './api'

export interface DraftMessage { id: string; text: string | null; image_url: string | null; image_description: string | null }
export type DraftFlag = 'ok' | 'attention' | 'skip'
export type DraftStatus = 'pending' | 'sending' | 'approved' | 'rejected' | 'sent' | 'superseded' | 'failed'
export interface Draft {
  draft_id: string
  authorized_answers?: { id: string; title: string }[]
  /** Fotos autorizadas anexadas pelo agente; vão depois do texto. */
  photos?: DraftPhoto[]
  person_id: string
  name: string | null
  text: string
  flag: DraftFlag
  reason: string | null
  incoming: DraftMessage[]
  persona: string | null
  /** Modo do redator escolhido pelo roteador, e o porquê da resposta. */
  mode?: string | null
  mode_reason?: string | null
  why?: string | null
  judge?: JudgeSummary | null
  conversation?: ConversationSummary | null
  created_at: number
  status: DraftStatus
  detail: string | null
}

export interface DraftPhoto { id: string; description: string }

export interface LibraryPhoto {
  id: string
  file: string
  description: string
  tags: string[]
  enabled: boolean
  analyzed_by: string | null
  analyzed_at: number | null
  missing: boolean
}
export interface PhotoLibraryView { folder: string | null; items: LibraryPhoto[]; pending: string[] }

export interface JudgeSummary {
  intencao_declarada: string; evidencia: string | null; compatibilidade: number
  risco_de_enrolacao: string; vale_investir: string; leitura_seca: string
}
export interface ConversationSummary { intencao: string; clima: string; reciprocidade: string; fase: string; resumo: string }

/** Modos do redator (agent/router.py). */
export const MODE_LABEL: Record<string, string> = {
  abertura: 'Abertura', rapport: 'Rapport', flerte: 'Flerte', casual_direto: 'Casual direto',
  serio: 'Sério', convite: 'Convite', recuo: 'Recuo', retomada: 'Retomada',
}
export const VERDICT_LABEL: Record<string, string> = { sim: 'vale investir', so_se_estiver_afim: 'só se estiver afim', nao: 'não vale' }
export const INTENT_LABEL: Record<string, string> = { casual: 'casual', serio: 'sério', aberto: 'aberto', amizade: 'amizade', indefinido: 'indefinido' }

export interface Provider { id: string; label: string; available: boolean }
/** Etapas do agente que podem ter modelo próprio. */
export type StageId = 'analysis' | 'judge' | 'persona' | 'reader' | 'draft' | 'images'
/** model null = padrão do provedor (Ollama) ou do plano (ChatGPT). */
export interface StageChoice { provider: string; model: string | null; effort: string | null }
export const STAGES: { id: StageId; title: string; hint: string; vision: boolean }[] = [
  { id: 'judge', title: 'Juiz de perfis', hint: 'Diz a real sobre cada match: intenção declarada, compatibilidade e se vale investir. Roda uma vez por pessoa, então vale um modelo forte com mais raciocínio.', vision: false },
  { id: 'persona', title: 'Estratégia por pessoa', hint: 'Cruza o seu perfil com o do match e define a abordagem. Roda uma vez por pessoa, então vale um modelo mais forte.', vision: false },
  { id: 'reader', title: 'Leitor da conversa', hint: 'Lê a conversa a cada mensagem e decide o modo da resposta (flerte, casual direto, recuo…). Um modelo rápido com raciocínio baixo costuma bastar.', vision: false },
  { id: 'draft', title: 'Respostas', hint: 'Escreve cada rascunho no modo escolhido. Roda a cada mensagem.', vision: false },
  { id: 'analysis', title: 'Análise de perfis', hint: 'Lê o seu perfil e o de cada match, com as fotos. Roda uma vez por perfil.', vision: true },
  { id: 'images', title: 'Fotos', hint: 'Descreve as fotos recebidas no chat e as do perfil que o redator pede para ver.', vision: true },
]
export interface AgentSettings {
  review_mode: 'manual' | 'auto'
  provider: string
  model: string
  vision_model: string
  /** Provedor ChatGPT: null = padrão do plano/modelo. */
  chatgpt_model: string | null
  chatgpt_vision_model: string | null
  chatgpt_effort: string | null
  /** Etapa ausente usa o padrão acima. */
  stages: Partial<Record<StageId, StageChoice>>
  auto_delay_min: number
  auto_delay_max: number
  auto_max_per_hour: number
  providers: Provider[]
}
export interface ChatGptLogin { state: 'idle' | 'pending' | 'success' | 'failed' | 'cancelled'; auth_url: string | null; error: string | null }
export interface ChatGptStatus { installed: boolean; logged_in: boolean; auth_type: string | null; plan: string | null; email: string | null; login: ChatGptLogin }
export interface ChatGptModel { id: string; label: string; default: boolean; vision: boolean; efforts: string[]; default_effort: string | null }
export const EFFORT_LABEL: Record<string, string> = {
  none: 'sem raciocínio', minimal: 'mínimo', low: 'baixo', medium: 'médio', high: 'alto', xhigh: 'muito alto', max: 'máximo', ultra: 'ultra',
}
export interface Version {
  answers_version?: string | null
  authorized_answers?: { id: string; title: string }[]
  version_id: string; kind: 'draft' | 'preview'
  provider: string | null; model: string | null; vision_model: string | null; effort: string | null
  /** Modelo de cada etapa (versões antigas não têm). */
  stages?: Partial<Record<StageId, StageChoice>> | null
  text: string | null; flag: string | null; reason: string | null
  persona: string | null; approach: string | null; voice: string | null
  mode?: string | null; mode_reason?: string | null; why?: string | null
  created_at: number; duration_ms: number | null; request_id: string | null; error: string | null
  scope?: RegenScope | null; target?: RegenTarget | null
}
export interface RegenRequest { request_id: string; person_id: string; fresh: boolean; scope: RegenScope | null; target: RegenTarget; state: 'queued' | 'running'; requested_at: number }

/** O que refazer numa regeração (backend/.../lab.py SCOPES), do leve ao profundo. */
export type RegenScope = 'draft' | 'reading' | 'judge' | 'persona' | 'analysis' | 'all'
export type RegenTarget = 'preview' | 'draft'
export const SCOPES: { id: RegenScope; title: string; short: string; hint: string; cost: string }[] = [
  { id: 'draft', title: 'Só a resposta', short: 'só a resposta', hint: 'Mesma leitura da conversa, mesma análise e estratégia. Só o redator escreve de novo.', cost: '1 chamada' },
  { id: 'reading', title: 'Ler a conversa de novo', short: 'leitura da conversa', hint: 'Relê clima, fase e intenção do zero (pode mudar o modo) e escreve a resposta.', cost: '2 chamadas' },
  { id: 'judge', title: 'Julgar de novo', short: 'juiz', hint: 'Novo veredito do juiz (útil depois de mudar "O que eu procuro"), leitura e resposta.', cost: '3 chamadas' },
  { id: 'persona', title: 'Nova estratégia', short: 'estratégia', hint: 'Refaz a estratégia para essa pessoa, a leitura e a resposta.', cost: '3 chamadas' },
  { id: 'analysis', title: 'Analisar o perfil de novo', short: 'análise do perfil', hint: 'Revê o perfil e as fotos dela, e com isso o juiz, a estratégia, a leitura e a resposta.', cost: '5 chamadas, com fotos' },
  { id: 'all', title: 'Tudo do zero', short: 'tudo do zero', hint: 'Igual à análise, e ainda esquece o que ela já contou na conversa.', cost: '5 chamadas, com fotos' },
]
export const SCOPE_LABEL = Object.fromEntries(SCOPES.map(s => [s.id, s.short])) as Record<RegenScope, string>
export const TARGET_LABEL: Record<RegenTarget, string> = { preview: 'prévia', draft: 'novo rascunho' }

export function scopeOf(item: { scope?: RegenScope | null; fresh?: boolean | null }): RegenScope | null {
  return item.scope ?? (item.fresh ? 'all' : null)
}

/** Pede a regeração ao agente e avisa o indicador de atividade. */
export async function requestRegen(token: string, personIds: string[], scope: RegenScope, target: RegenTarget) {
  const queued = await post<RegenRequest[]>('agent/regenerate', token, { person_ids: personIds, scope, target })
  pokeActivity()
  return queued
}
export const PROVIDER_LABEL: Record<string, string> = { ollama: 'Ollama', chatgpt_browser: 'ChatGPT' }
export interface LocalModel { name: string; size_gb: number; parameters: string | null; vision: boolean; tools: boolean }
export interface PromptItem { key: string; title: string; description: string; group: string; text: string; default: string; edited: boolean }
export interface PersonSummary {
  person_id: string; name: string | null; photo_url: string | null; updated_at: number; model: string | null; summary: string | null
  /** Juiz: compatibilidade 0-10, veredito e intenção declarada. */
  score?: number | null; verdict?: string | null; intent?: string | null
}
export interface PersonDetail extends PersonSummary {
  analysis: Record<string, unknown> | null; persona: Record<string, unknown> | null
  judge?: Record<string, unknown> | null; conversation?: Record<string, unknown> | null
}

/** O que a etapa usa de fato (mesma regra do agente em agent/stages.py). */
export function effectiveStage(settings: AgentSettings, stage: StageId): StageChoice {
  const vision = STAGES.find(s => s.id === stage)!.vision
  const custom = settings.stages[stage]
  if (custom) {
    if (custom.provider === 'chatgpt_browser') return custom
    return { provider: custom.provider, model: custom.model ?? (vision ? settings.vision_model : settings.model), effort: null }
  }
  if (settings.provider === 'chatgpt_browser') {
    return { provider: settings.provider, model: (vision ? settings.chatgpt_vision_model : null) ?? settings.chatgpt_model, effort: settings.chatgpt_effort }
  }
  return { provider: settings.provider, model: vision ? settings.vision_model : settings.model, effort: null }
}

export function sameStages(a: AgentSettings['stages'], b: AgentSettings['stages']) {
  return STAGES.every(({ id }) => JSON.stringify(a[id] ?? null) === JSON.stringify(b[id] ?? null))
}

/** Varredura do backend (POST inbox/sweep; progresso em GET inbox). */
export interface SweepStatus {
  state: 'idle' | 'running' | 'done' | 'stopped' | 'cancelled' | 'failed'
  checked: number; openers: number; replies: number; skipped: number; errors: number
  error: string | null; started_at: number | null; finished_at: number | null
}
export interface InboxStatus { sweep: SweepStatus; pending: unknown[]; processing: unknown[] }

/** Atividade do agente (GET agent/activity). */
export interface ActivityTask {
  kind: 'job' | 'preview' | 'decision'
  person_id: string; name: string | null
  stage: string | null; stage_label: string | null; started_at: number; stage_at: number | null
  messages?: number | null; attempt?: number | null; action?: string | null; fresh?: boolean | null
  scope?: RegenScope | null; target?: RegenTarget | null
  outcome?: string | null; detail?: string | null; finished_at?: number | null; duration_ms?: number | null
}
export interface QueuedItem {
  kind: 'job' | 'preview'; person_id: string; name: string | null; messages?: number | null
  state: 'waiting' | 'ready' | 'processing' | 'queued' | 'running'; ready_at?: number | null; attempts?: number | null; fresh?: boolean | null
  scope?: RegenScope | null; target?: RegenTarget | null
}
export interface Activity {
  agent: { online: boolean; heartbeat_at: number | null; started_at: number | null; provider: string | null; model: string | null; review_mode: string | null }
  current: ActivityTask | null
  queue: QueuedItem[]
  sweep: SweepStatus
  drafts_pending: number
  recent: ActivityTask[]
  stages: Record<string, string>
}

export const ACTIVITY_EVENT = 'agent-activity:refresh'
/** Pede ao indicador de atividade para consultar já (depois de uma ação). */
export function pokeActivity() {
  window.dispatchEvent(new Event(ACTIVITY_EVENT))
}

export type Decision = 'approve' | 'edit' | 'reject'

export async function decide(token: string, draft: Draft, action: Decision, text?: string, photos?: string[]) {
  const result = await post<Draft>('drafts/decide', token, { person_id: draft.person_id, draft_id: draft.draft_id, action, text, photos })
  pokeActivity()
  return result
}

export const STATUS_LABEL: Record<DraftStatus, string> = {
  pending: 'Aguardando você',
  sending: 'Enviando (automático)',
  approved: 'Aprovado, enviando…',
  rejected: 'Rejeitado',
  sent: 'Enviado',
  superseded: 'Substituído',
  failed: 'Falhou',
}

export function isRedisMissing(error: unknown) {
  return (error as ApiError | null)?.code === 'AGENT_REQUIRES_REDIS'
}

export function ago(ms: number) {
  const minutes = Math.round((Date.now() - ms) / 60000)
  if (minutes < 1) return 'agora'
  if (minutes < 60) return `há ${minutes} min`
  const hours = Math.round(minutes / 60)
  return hours < 24 ? `há ${hours} h` : `há ${Math.round(hours / 24)} d`
}
