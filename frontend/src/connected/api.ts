import { clearCache } from './cache'

export interface Detail { name: string; value: string }

export interface Person {
  id: string
  name: string
  age: number | null
  city: string | null
  image_url: string | null
  verified: boolean | null
  status: string | null
  about: string | null
  intention: string | null
  distance: string | null
  distance_km: number | null
  online: boolean
  languages: string[]
  interests: string[]
  unread: boolean
  last_message: string | null
  photos: Photo[]
  details: Detail[]
  favourite: boolean | null
  match: boolean | null
  liked_you: boolean
  blurred: boolean
}

export interface LikesStatus {
  day: string
  used_today: number
  remaining: number
  limit: number
  source: 'badoo' | 'learned' | 'estimated'
  reached: boolean
}

export interface VoteResult {
  result: 'accepted' | 'match' | 'quota_reached' | 'action_required' | 'message'
  message: string | null
  can_chat: boolean
  likes: LikesStatus | null
}

export type GenderChoice = 'men' | 'women' | 'everyone'
export interface DistanceOption { value: string; label: string; position: number }
export interface IntentionOption { id: number; label: string }
export interface FilterOption { id: string; label: string; selected: boolean }
export type FilterKind = 'single' | 'multi' | 'range'
export interface FilterGroup {
  id: string; title: string; kind: FilterKind; multi: boolean; locked: boolean; can_relax: boolean
  options: FilterOption[]
  /** Só em filtros de faixa: opções do limite máximo. */
  max_options: FilterOption[]
}
export interface SearchSettings {
  gender: GenderChoice
  age_min: number; age_max: number; age_start: number; age_end: number; age_min_range: number
  distance_km: number | null; distance_min_km: number | null; distance_max_km: number | null
  distances: DistanceOption[]; distance_value: string | null
  intentions: IntentionOption[]; intention_id: number | null
  filters: FilterGroup[]
  /** Limite informado pelo servidor; null = sem limite nesta sessão. */
  max_filters: number | null
  active_filters: number
  location_name: string | null
  location_id: number | null
}

export interface LocationResult { city_id: number; name: string; region: string | null; country: string | null; label: string }
export interface FilterChoice { options: string[]; max_options?: string[]; can_relax: boolean }
export interface SearchEdits {
  gender?: GenderChoice
  age_start?: number
  age_end?: number
  distance_km?: number
  distance_value?: string
  intention_id?: number
  /** Lista completa dos filtros avançados ativos (substitui a atual). */
  filters?: Record<string, FilterChoice>
}

export interface Photo { id: string; url: string }

export interface ChatMessage {
  id: string
  text: string | null
  own: boolean
  created_at: number | null
  kind: number
  image_url: string | null
  deleted: boolean
  system: boolean
}

export interface MessagesPage {
  items: ChatMessage[]
  has_more: boolean
  next_cursor: string | null
  next_before: number | null
}

export interface PeoplePage {
  items: Person[]
  next_cursor: string | null
  next_offset: number | null
  has_more: boolean
  likes_remaining: number | null
}

export class ApiError extends Error {
  constructor(public code: string, message: string) { super(message) }
}

async function send<T>(path: string, token: string, init: RequestInit, signal?: AbortSignal): Promise<T> {
  let response: Response
  try {
    response = await fetch(`/api/v1/${path}`, {
      ...init,
      // Sem chave em memória, o cookie HttpOnly de sessão (mesma origem) autentica.
      headers: { ...(token ? { Authorization: `Bearer ${token}` } : {}), Accept: 'application/json', ...init.headers },
      cache: 'no-store', redirect: 'error', signal,
    })
  } catch (error) {
    if (signal?.aborted) throw error
    throw new ApiError('BACKEND_UNAVAILABLE', 'Não foi possível acessar o servidor. Confira se o backend está em execução.')
  }
  let body
  try { body = await response.json() } catch {
    throw new ApiError('BACKEND_UNAVAILABLE', 'O servidor não retornou uma resposta válida.')
  }
  if (response.status === 401) {
    clearCache()
    throw new ApiError('UNAUTHORIZED', 'A chave de acesso é inválida. Conecte novamente.')
  }
  if (!response.ok) throw new ApiError(body.error?.code ?? 'REQUEST_FAILED', body.error?.message ?? 'Não foi possível concluir a consulta.')
  return body as T
}

export function request<T>(path: string, token: string, signal?: AbortSignal): Promise<T> {
  return send<T>(path, token, { method: 'GET' }, signal)
}

export function post<T>(path: string, token: string, payload: unknown, signal?: AbortSignal): Promise<T> {
  return send<T>(path, token, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) }, signal)
}

export function put<T>(path: string, token: string, payload: unknown, signal?: AbortSignal): Promise<T> {
  return send<T>(path, token, { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) }, signal)
}

export function patch<T>(path: string, token: string, payload: unknown, signal?: AbortSignal): Promise<T> {
  return send<T>(path, token, { method: 'PATCH', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) }, signal)
}

export function del<T>(path: string, token: string, signal?: AbortSignal): Promise<T> {
  return send<T>(path, token, { method: 'DELETE' }, signal)
}
