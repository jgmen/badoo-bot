import { useEffect, useRef, useState, type FormEvent } from 'react'
import { Icon } from '../components/Icon'
import { RemoteImage } from './PhotoGallery'
import { ApiError, post, request, type ChatMessage, type MessagesPage, type Person } from './api'

function timeLabel(timestamp: number | null) {
  const date = timestamp ? new Date(timestamp * 1000) : null
  return date && !Number.isNaN(date.getTime()) ? new Intl.DateTimeFormat('pt-BR', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' }).format(date) : ''
}

export function Conversation({ person, token }: { person: Person; token: string }) {
  const [data, setData] = useState<MessagesPage | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<Error | null>(null)
  const [pagination, setPagination] = useState('')
  const [revision, setRevision] = useState(0)
  const [draft, setDraft] = useState('')
  const [sending, setSending] = useState(false)
  const [sendError, setSendError] = useState<Error | null>(null)
  const end = useRef<HTMLDivElement>(null)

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
    request<MessagesPage>(path, token, controller.signal).then(result => {
      if (controller.signal.aborted) return
      setData(old => old && pagination ? {
        ...result,
        items: Array.from(new Map([...result.items, ...old.items].map(message => [message.id, message])).values()).sort((a, b) => (a.created_at ?? 0) - (b.created_at ?? 0)),
      } : result)
      if (!pagination) requestAnimationFrame(() => end.current?.scrollIntoView({ block: 'end' }))
    }).catch(reason => {
      if (!controller.signal.aborted) setError(reason instanceof Error ? reason : new Error('Não foi possível carregar a conversa.'))
    }).finally(() => { if (!controller.signal.aborted) setLoading(false) })
    return () => controller.abort()
  }, [person.id, token, pagination, revision])
  return <div className="real-conversation" aria-busy={loading}>
    <div className="chat-messages">
      {data?.has_more && <button className="outline-button real-more" disabled={loading} onClick={() => setPagination(data.next_cursor ? `cursor=${encodeURIComponent(data.next_cursor)}` : `before=${data.next_before}`)}>Carregar mensagens anteriores</button>}
      {error && <div className="real-error" role="alert"><p>{error.message}</p><button className="outline-button" onClick={() => setRevision(value => value + 1)}>Tentar novamente</button></div>}
      {loading && <div className="real-loading" role="status"><span className="real-spinner" />Carregando mensagens…</div>}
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
    <form className="real-composer" onSubmit={sendMessage}>
      <textarea
        aria-label="Mensagem"
        placeholder="Escreva uma mensagem"
        rows={1}
        maxLength={1000}
        value={draft}
        disabled={sending}
        onChange={event => setDraft(event.target.value)}
        onKeyDown={event => { if (event.key === 'Enter' && !event.shiftKey) { event.preventDefault(); void sendMessage(event) } }}
      />
      <button type="submit" className="icon-button real-send" aria-label="Enviar mensagem" disabled={sending || !draft.trim()}><Icon name="send" size={21} /></button>
    </form>
  </div>
}
