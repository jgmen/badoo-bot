import { useState } from 'react'
import { Icon } from '../components/Icon'
import { RemoteImage } from './PhotoGallery'
import { decide, type Decision, type Draft } from './agent'

const FLAG_LABEL = { attention: 'Precisa de você', skip: 'Sem resposta sugerida' } as const

// Rascunho do agente: mensagens recebidas, sugestão editável e a decisão.
// Aprovar com o texto alterado vira "editar"; o envio é feito pelo agente.
export function DraftCard({ draft, token, compact = false, onDone }: {
  draft: Draft
  token: string
  compact?: boolean
  onDone: (draft: Draft, action: Decision) => void
}) {
  const [text, setText] = useState(draft.text)
  const [busy, setBusy] = useState<Decision | null>(null)
  const [error, setError] = useState<string | null>(null)
  const edited = text.trim() !== draft.text.trim()

  async function act(action: 'send' | 'reject') {
    if (busy) return
    const decision: Decision = action === 'reject' ? 'reject' : edited ? 'edit' : 'approve'
    setBusy(decision); setError(null)
    try {
      const result = await decide(token, draft, decision, decision === 'edit' ? text.trim() : undefined)
      onDone(result, decision)
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Não foi possível registrar a decisão.')
      setBusy(null)
    }
  }

  return <article className={`agent-draft ${compact ? 'compact' : ''} ${draft.flag !== 'ok' ? `flag-${draft.flag}` : ''}`}>
    {!compact && <header><strong>{draft.name || 'Conversa'}</strong><small>{new Intl.DateTimeFormat('pt-BR', { hour: '2-digit', minute: '2-digit' }).format(draft.created_at)}</small></header>}
    {!compact && draft.incoming.length > 0 && <div className="agent-incoming">{draft.incoming.map(message => <div key={message.id} className="agent-incoming-message">
      {message.image_url && <RemoteImage url={message.image_url} label="Imagem recebida" className="agent-incoming-image" />}
      <p>{message.text}{message.image_description && <em> [foto: {message.image_description}]</em>}</p>
    </div>)}</div>}
    {draft.flag !== 'ok' && <p className="agent-flag"><Icon name="info" size={16} /><span><strong>{FLAG_LABEL[draft.flag]}</strong>{draft.reason && `: ${draft.reason}`}</span></p>}
    {draft.persona && !compact && <p className="agent-persona"><Icon name="person" size={15} />{draft.persona}</p>}
    <label className="agent-draft-text">
      <span>{compact ? 'Sugestão do agente' : 'Resposta sugerida'}{edited && <em> · editada</em>}</span>
      <textarea value={text} maxLength={1000} rows={compact ? 2 : 3} disabled={!!busy} placeholder="Escreva a resposta" onChange={event => setText(event.target.value)} />
    </label>
    {error && <p className="agent-error" role="alert">{error}</p>}
    <div className="agent-draft-actions">
      <button className="outline-button" disabled={!!busy} onClick={() => act('reject')}>{busy === 'reject' ? 'Rejeitando…' : 'Rejeitar'}</button>
      <button className="agent-send" disabled={!!busy || !text.trim()} onClick={() => act('send')}><Icon name="send" size={16} />{busy && busy !== 'reject' ? 'Enviando…' : edited ? 'Enviar editada' : 'Aprovar e enviar'}</button>
    </div>
  </article>
}
