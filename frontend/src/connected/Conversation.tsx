import { useEffect, useRef, useState, type FormEvent } from 'react'
import { Icon } from '../components/Icon'
import { RemoteImage } from './PhotoGallery'
import { ApiError, post, type ChatMessage, type MessagesPage, type Person } from './api'
import { DraftCard } from './DraftCard'
import type { Draft } from './agent'
import { LoadingState } from '../components/LoadingState'
import { readCache, sameData, writeCache } from './cache'
import { useDataTransition } from './useDataTransition'
import { query } from './query'

function timeLabel(timestamp: number | null) {
  const date = timestamp ? new Date(timestamp * 1000) : null
  return date && !Number.isNaN(date.getTime()) ? new Intl.DateTimeFormat('pt-BR', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' }).format(date) : ''
}

export function Conversation({ person, token, agentDraft = null, onDraftDone }: { person: Person; token: string; agentDraft?: Draft | null; onDraftDone?: () => void }) {
  const [handled, setHandled] = useState<string | null>(null)
  const [agentNote, setAgentNote] = useState<string | null>(null)

  function draftDone(action: string) {
    setHandled(agentDraft?.draft_id ?? null)
    onDraftDone?.()
    if (action === 'reject') { setAgentNote('Rascunho descartado.'); return }
    // O envio é feito pelo agente; recarrega a conversa quando ele tiver enviado.
    setAgentNote('Aprovado. O agente envia em instantes.')
    for (const delay of [6000, 15000]) window.setTimeout(() => setRevision(value => value + 1), delay)
  }
  const cacheKey = `messages:${person.id}`
  const [data, setData] = useState<MessagesPage | null>(() => readCache<MessagesPage>(cacheKey))
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<Error | null>(null)
  const [pagination, setPagination] = useState('')
  const [revision, setRevision] = useState(0)
  const [draft, setDraft] = useState('')
  const [sending, setSending] = useState(false)
  const [sendError, setSendError] = useState<Error | null>(null)
  const end = useRef<HTMLDivElement>(null)
  const messages = useRef<HTMLDivElement>(null)
  const loadedRevision = useRef(revision)
  const latestData = useRef(data)
  latestData.current = data
  useDataTransition(messages, data, cacheKey)
  useEffect(() => { if (data) writeCache(cacheKey, data) }, [cacheKey, data])

  async function sendMessage(event: FormEvent) {
    event.preventDefault()
    const text = draft.trim()
    if (!text || sending) return
    setSending(true); setSendError(null)
    try {
      const saved = await post<ChatMessage>('messages', token, { person_id: person.id, text })
      setDraft('')
      setData(old => {
        const items = Array.from(new Map([...(old?.items ?? []), saved].map(m => [m.id, m])).values())
          .sort((a, b) => (a.created_at ?? 0) - (b.created_at ?? 0))
        return { items, has_more: old?.has_more ?? false, next_cursor: old?.next_cursor ?? null, next_before: old?.next_before ?? null }
      })
      requestAnimationFrame(() => end.current?.scrollIntoView({ block: 'end' }))
    } catch (reason) {
      setSendError(reason instanceof Error ? reason : new ApiError('REQUEST_FAILED', 'Não foi possível enviar a mensagem.'))
    } finally {
      setSending(false)
    }
  }

  useEffect(() => {
    const controller = new AbortController()
    setLoading(true); setError(null)
    const path = `messages?person_id=${encodeURIComponent(person.id)}${pagination ? `&${pagination}` : ''}`
    const force = loadedRevision.current !== revision
    loadedRevision.current = revision
    query<MessagesPage>(path, token, { cacheKey, force, merge: pagination ? (old, result) => ({
      ...result,
      items: Array.from(new Map([...result.items, ...(old?.items ?? [])].map(message => [message.id, message])).values()).sort((a, b) => (a.created_at ?? 0) - (b.created_at ?? 0)),
    }) : undefined }).then(result => {
      if (controller.signal.aborted) return
      const changed = !sameData(latestData.current, result)
      setData(old => sameData(old, result) ? old : result)
      if (!pagination && changed) requestAnimationFrame(() => end.current?.scrollIntoView({ block: 'end' }))
    }).catch(reason => {
      if (!controller.signal.aborted) setError(reason instanceof Error ? reason : new Error('Não foi possível carregar a conversa.'))
    }).finally(() => { if (!controller.signal.aborted) setLoading(false) })
    return () => controller.abort()
  }, [person.id, token, pagination, revision])
  return <div className="real-conversation" aria-busy={loading}>
    <div className="chat-messages" ref={messages}>
      {data?.has_more && <button className="outline-button real-more" aria-disabled={loading} onClick={() => { if (!loading) setPagination(data.next_cursor ? `cursor=${encodeURIComponent(data.next_cursor)}` : `before=${data.next_before}`) }}>Carregar mensagens anteriores</button>}
      {error && <div className="real-error" role="alert"><p>{error.message}</p><button className="outline-button" onClick={() => setRevision(value => value + 1)}>Tentar novamente</button></div>}
      {loading && (!data || pagination) && <LoadingState label="Carregando mensagens…" layout={data ? undefined : 'messages'} />}
      {!loading && !error && data?.items.length === 0 && <div className="real-empty"><Icon name="chat" size={35} /><p>Esta conversa ainda não tem mensagens.</p></div>}
      {data?.items.map(message => <div className={`message-row ${message.own ? 'own' : ''} ${message.system ? 'real-system-message' : ''}`} key={message.id}>
        <div className="message-bubble">
          {message.image_url && !message.deleted && <RemoteImage url={message.image_url} label="Imagem da conversa" className="real-message-image" />}
          <p>{message.deleted ? 'Mensagem removida' : message.text || (message.image_url ? '' : 'Mensagem de mídia')}</p>
          <small>{timeLabel(message.created_at)}</small>
        </div>
      </div>)}<div ref={end} />
    </div>
    {sendError && <div className="real-error" role="alert"><p>{sendError.message}</p></div>}
    {agentNote && <p className="agent-chat-note" role="status">{agentNote}</p>}
    {agentDraft && agentDraft.draft_id !== handled && <div className="agent-chat-draft"><DraftCard key={agentDraft.draft_id} draft={agentDraft} token={token} compact onDone={(_, action) => draftDone(action)} /></div>}
    <form className="real-composer" onSubmit={sendMessage}>
      <textarea
        aria-label="Mensagem"
        placeholder="Escreva uma mensagem"
        rows={1}
        maxLength={1000}
        value={draft}
        disabled={sending}
        onChange={event => setDraft(event.target.value)}
        onKeyDown={event => { if (event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing) { event.preventDefault(); void sendMessage(event) } }}
      />
      <button type="submit" className="icon-button real-send" aria-label="Enviar mensagem" disabled={sending || !draft.trim()}><Icon name="send" size={21} /></button>
    </form>
  </div>
}
