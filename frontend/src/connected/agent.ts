// Tipos e chamadas do agente de conversa (rascunhos, configuração, prompts).
import { post, type ApiError } from './api'

export interface DraftMessage { id: string; text: string | null; image_url: string | null; image_description: string | null }
export type DraftFlag = 'ok' | 'attention' | 'skip'
export type DraftStatus = 'pending' | 'sending' | 'approved' | 'rejected' | 'sent' | 'superseded' | 'failed'
export interface Draft {
  draft_id: string
  person_id: string
  name: string | null
  text: string
  flag: DraftFlag
  reason: string | null
  incoming: DraftMessage[]
  persona: string | null
  created_at: number
  status: DraftStatus
  detail: string | null
}

export interface Provider { id: string; label: string; available: boolean }
/** Etapas do agente que podem ter modelo próprio. */
export type StageId = 'analysis' | 'persona' | 'draft' | 'images'
/** model null = padrão do provedor (Ollama) ou do plano (ChatGPT). */
export interface StageChoice { provider: string; model: string | null; effort: string | null }
export const STAGES: { id: StageId; title: string; hint: string; vision: boolean }[] = [
  { id: 'persona', title: 'Estratégia por pessoa', hint: 'Cruza o seu perfil com o do match e define a abordagem. Roda uma vez por pessoa, então vale um modelo mais forte.', vision: false },
  { id: 'draft', title: 'Respostas', hint: 'Escreve cada rascunho. Roda a cada mensagem: um modelo mais leve responde mais rápido e gasta menos.', vision: false },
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
  version_id: string; kind: 'draft' | 'preview'
  provider: string | null; model: string | null; vision_model: string | null; effort: string | null
  /** Modelo de cada etapa (versões antigas não têm). */
  stages?: Partial<Record<StageId, StageChoice>> | null
  text: string | null; flag: string | null; reason: string | null
  persona: string | null; approach: string | null; voice: string | null
  created_at: number; duration_ms: number | null; request_id: string | null; error: string | null
}
export interface RegenRequest { request_id: string; person_id: string; fresh: boolean; state: 'queued' | 'running'; requested_at: number }
export const PROVIDER_LABEL: Record<string, string> = { ollama: 'Ollama', chatgpt_browser: 'ChatGPT' }
export interface LocalModel { name: string; size_gb: number; parameters: string | null; vision: boolean; tools: boolean }
export interface PromptItem { key: string; title: string; description: string; text: string; default: string; edited: boolean }
export interface PersonSummary { person_id: string; name: string | null; photo_url: string | null; updated_at: number; model: string | null; summary: string | null }
export interface PersonDetail extends PersonSummary { analysis: Record<string, unknown> | null; persona: Record<string, unknown> | null }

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

export type Decision = 'approve' | 'edit' | 'reject'

export function decide(token: string, draft: Draft, action: Decision, text?: string) {
  return post<Draft>('drafts/decide', token, { person_id: draft.person_id, draft_id: draft.draft_id, action, text })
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
