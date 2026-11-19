import { useState } from 'react'
import { Icon } from '../components/Icon'
import { LibraryImage } from './LibraryImage'
import { RemoteImage } from './PhotoGallery'
import { decide, INTENT_LABEL, MODE_LABEL, requestRegen, SCOPES, VERDICT_LABEL, type Decision, type Draft, type RegenScope } from './agent'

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
  const [regen, setRegen] = useState<RegenScope | null>(null)
  const [asking, setAsking] = useState(false)
  const attached = draft.photos ?? []
  const [photos, setPhotos] = useState<string[]>(() => attached.map(p => p.id))
  const edited = text.trim() !== draft.text.trim()
  // Cada linha não vazia sai como uma mensagem (agent.graph.split_messages).
  const parts = text.split('\n').filter(line => line.trim()).length

  // Outra versão vira o novo rascunho pendente (substitui este card quando chega).
  async function another(scope: RegenScope) {
    if (asking) return
    setAsking(true); setError(null)
    try { await requestRegen(token, [draft.person_id], scope, 'draft'); setRegen(scope) }
    catch (reason) { setError(reason instanceof Error ? reason.message : 'Não foi possível pedir outra resposta.') }
    finally { setAsking(false) }
  }

  async function act(action: 'send' | 'reject') {
    if (busy) return
    const decision: Decision = action === 'reject' ? 'reject' : edited ? 'edit' : 'approve'
    setBusy(decision); setError(null)
    try {
      const result = await decide(token, draft, decision, decision === 'edit' ? text.trim() : undefined, decision === 'reject' ? undefined : photos)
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
    {(draft.mode || draft.judge) && <div className="agent-reading">
      {draft.mode && <span className={`agent-chip mode-${draft.mode}`} title={draft.mode_reason ?? undefined}>{MODE_LABEL[draft.mode] ?? draft.mode}</span>}
      {draft.judge && <span className={`agent-chip verdict-${draft.judge.vale_investir}`} title={draft.judge.leitura_seca}>{draft.judge.compatibilidade}/10 · {VERDICT_LABEL[draft.judge.vale_investir] ?? draft.judge.vale_investir}</span>}
      {draft.conversation && !compact && <span className="agent-chip">{draft.conversation.clima} · reciprocidade {draft.conversation.reciprocidade} · {INTENT_LABEL[draft.conversation.intencao] ?? draft.conversation.intencao}</span>}
    </div>}
    {!!draft.authorized_answers?.length && <p className="agent-why"><strong>Orientações usadas:</strong> {draft.authorized_answers.map(a => a.title).join(' · ')}</p>}
    {draft.why && <p className="agent-why"><strong>Por quê:</strong> {draft.why}{draft.mode_reason && !compact && <small> · modo {MODE_LABEL[draft.mode ?? ''] ?? draft.mode}: {draft.mode_reason}</small>}</p>}
    {draft.judge?.leitura_seca && !compact && <p className="agent-persona"><Icon name="info" size={15} />{draft.judge.leitura_seca}</p>}
    {draft.persona && !compact && <p className="agent-persona"><Icon name="person" size={15} />{draft.persona}</p>}
    <label className="agent-draft-text">
      <span>{compact ? 'Sugestão do agente' : 'Resposta sugerida'}{edited && <em> · editada</em>}{parts > 1 && <em> · {parts} mensagens</em>}</span>
      <textarea value={text} maxLength={1000} rows={Math.max(compact ? 2 : 3, parts)} disabled={!!busy} placeholder="Escreva a resposta (cada linha vira uma mensagem)" title="Cada linha é enviada como uma mensagem separada" onChange={event => setText(event.target.value)} />
    </label>
    {attached.length > 0 && <fieldset className="agent-draft-photos" disabled={!!busy}>
      <legend>Fotos anexadas · vão depois do texto</legend>
      {attached.map(photo => <label key={photo.id} className="agent-draft-photo">
        <input type="checkbox" checked={photos.includes(photo.id)} onChange={event => setPhotos(current => event.target.checked ? [...current, photo.id] : current.filter(id => id !== photo.id))} />
        <LibraryImage id={photo.id} token={token} label={photo.description} className="agent-draft-photo-image" />
        <span>{photo.description}</span>
      </label>)}
    </fieldset>}
    {error && <p className="agent-error" role="alert">{error}</p>}
    {regen && <p className="agent-regen-pending" role="status"><span className="agent-activity-spinner" aria-hidden="true" />Gerando {regen === 'draft' ? 'outra resposta' : `de novo (${SCOPES.find(s => s.id === regen)!.title.toLowerCase()})`}. O rascunho é trocado aqui quando ficar pronto; este continua valendo até lá.</p>}
    <div className="agent-draft-actions">
      <div className="agent-draft-regen">
        <button type="button" className="outline-button" disabled={!!busy || asking || !!regen} onClick={() => another('draft')}>{asking ? 'Pedindo…' : 'Outra resposta'}</button>
        <details className="agent-regen-menu">
          <summary aria-label="Mais opções de regerar"><Icon name="chevron" size={14} /></summary>
          <div role="menu">{SCOPES.filter(s => s.id !== 'draft').map(s => <button type="button" role="menuitem" key={s.id} disabled={!!busy || asking || !!regen} onClick={event => { (event.currentTarget.closest('details') as HTMLDetailsElement).open = false; void another(s.id) }}>
            <strong>{s.title}</strong><small>{s.cost}</small>
          </button>)}</div>
        </details>
      </div>
      <button className="outline-button" disabled={!!busy} onClick={() => act('reject')}>{busy === 'reject' ? 'Rejeitando…' : 'Rejeitar'}</button>
      <button className="agent-send" disabled={!!busy || !text.trim()} onClick={() => act('send')}><Icon name="send" size={16} />{busy && busy !== 'reject' ? 'Enviando…' : edited ? 'Enviar editada' : 'Aprovar e enviar'}{!busy && photos.length > 0 && ` + ${photos.length} foto${photos.length > 1 ? 's' : ''}`}</button>
    </div>
  </article>
}
