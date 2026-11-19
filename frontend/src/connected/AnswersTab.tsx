import { useEffect, useState } from 'react'
import { patch, put, request } from './api'
import type { LibraryPhoto, PhotoLibraryView } from './agent'
import { LibraryImage } from './LibraryImage'

interface Answer {
  id: string
  title: string
  situation: string
  information: string
  conditions: string
  kind: 'guidance' | 'exact' | 'photo_request'
  photos: string[]
  review: boolean
  enabled: boolean
}
interface Catalog { items: Answer[] }

const PRESETS = [
  { title: 'Autenticidade das fotos', situation: 'Perguntam se sou fake, se o perfil é verdadeiro ou se sou eu nas fotos.', conditions: 'Confirme apenas o que for verdade sobre as fotos. Perguntas sobre uso de IA são outro assunto e exigem revisão.', kind: 'guidance' },
  { title: 'Mais fotos', situation: 'Pedem mais fotos minhas.', conditions: 'Mandar só fotos da pasta autorizada, uma de cada vez. Não dizer que a foto é de agora.', kind: 'photo_request' },
  { title: 'Onde moro', situation: 'Perguntam onde moro ou de onde sou.', conditions: 'Compartilhar somente a cidade ou região informada, sem deduzir endereço ou localização atual.', kind: 'guidance' },
  { title: 'Pix', situation: 'A pessoa pede minha chave Pix.', conditions: 'Somente se houver pedido explícito; nunca cobrar ou prometer intimidade em troca.', kind: 'exact' },
  { title: 'Convite para sair', situation: 'Convidam para sair ou querem marcar encontro.', conditions: 'Considerar o histórico: não desfazer encontros já combinados nem repetir automaticamente uma recusa antiga.', kind: 'guidance' },
] as const

export function AnswersTab({ token }: { token: string }) {
  const [items, setItems] = useState<Answer[] | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)
  const [dirty, setDirty] = useState(false)
  const [saved, setSaved] = useState(false)
  const [preset, setPreset] = useState('custom')
  const [library, setLibrary] = useState<PhotoLibraryView | null>(null)
  useEffect(() => {
    const controller = new AbortController()
    request<Catalog>('agent/answers', token).then(data => {
      if (!controller.signal.aborted) setItems(data.items.map(item => ({ ...item, photos: item.photos ?? [] })))
    }).catch(e => { if (!controller.signal.aborted) setError(e.message) })
    request<PhotoLibraryView>('agent/photos', token, controller.signal).then(setLibrary).catch(() => {})
    return () => controller.abort()
  }, [token])
  const photos = library?.items ?? []
  function change(next: Answer[]) { setItems(next); setDirty(true); setSaved(false) }
  function update(index: number, patch: Partial<Answer>) {
    change(items!.map((item, i) => i === index ? { ...item, ...patch } : item))
  }
  async function save() {
    setBusy(true); setError(null)
    try {
      const result = await put<Catalog>('agent/answers', token, { items })
      setItems(result.items); setDirty(false); setSaved(true)
    } catch (e) { setError(e instanceof Error ? e.message : 'Não foi possível salvar.') }
    finally { setBusy(false) }
  }
  return <section className="agent-answers">
    <p className="real-list-note">Cadastre informações verdadeiras e suas preferências. O agente reconhece perguntas parecidas e usa essas informações para responder no contexto, sem copiar uma resposta fixa. Salvar vale nas próximas gerações; rascunhos existentes não são reescritos.</p>
    <p className="real-muted">Pix e outros valores exatos sempre passam por revisão. Pedidos de foto usam só as fotos autorizadas abaixo, enviadas depois do texto. Confirmar fotos suas não significa negar assistência de IA.</p>
    {error && <p className="agent-error" role="alert">{error}</p>}
    <PhotoLibrarySection token={token} library={library} onChange={setLibrary} />
    {items === null ? <p role="status">{error ? 'Não foi possível carregar as orientações. Reabra esta aba para tentar novamente.' : 'Carregando…'}</p> : <>
      <fieldset disabled={busy}>
        <legend>Informações autorizadas</legend>
        {items.map((item, index) => <details className="agent-answer" key={item.id} open>
          <summary>{item.title || 'Nova orientação'}{!item.enabled && ' · desativada'}</summary>
          <label>Título<input value={item.title} maxLength={100} onChange={e => update(index, { title: e.target.value })} /></label>
          <label>Quando usar<textarea value={item.situation} maxLength={1000} rows={2} placeholder="Descreva a pergunta ou situação; pode incluir exemplos." onChange={e => update(index, { situation: e.target.value })} /></label>
          <label>Informação verdadeira ou preferência sua<textarea value={item.information} maxLength={2000} rows={3} placeholder="Ex.: prefiro conversar mais antes de combinar um encontro. Para Pix, informe somente a chave exata." onChange={e => update(index, { information: e.target.value })} /></label>
          <label>Condições e limites<textarea value={item.conditions} maxLength={1000} rows={2} onChange={e => update(index, { conditions: e.target.value })} /></label>
          <label>Tipo<select value={item.kind} onChange={e => update(index, { kind: e.target.value as Answer['kind'] })}>
            <option value="guidance">Informação ou preferência</option><option value="exact">Valor exato (Pix, contato)</option><option value="photo_request">Pedido de foto</option>
          </select></label>
          {(photos.length > 0 || item.kind === 'photo_request') && <fieldset className="answer-photos">
            <legend>Fotos que o agente pode mandar</legend>
            <p className="real-muted">{item.kind === 'photo_request' && !item.photos.length ? 'Nenhuma marcada: pode usar qualquer foto ativada da pasta.' : 'O agente só anexa as fotos marcadas, quando combinarem com a conversa.'}</p>
            {photos.length === 0 && <p className="real-muted">Nenhuma foto analisada na pasta ainda.</p>}
            {photos.map(photo => <label key={photo.id} className={`answer-photo ${photo.enabled ? '' : 'disabled'}`}>
              <input type="checkbox" checked={item.photos.includes(photo.id)} onChange={e => update(index, { photos: e.target.checked ? [...item.photos, photo.id] : item.photos.filter(id => id !== photo.id) })} />
              <LibraryImage id={photo.id} token={token} label={photo.description} className="answer-photo-image" />
              <span>{photo.description}{!photo.enabled && ' · desativada'}</span>
            </label>)}
          </fieldset>}
          <label className="answer-check"><input type="checkbox" checked={item.enabled} onChange={e => update(index, { enabled: e.target.checked })} />Ativada</label>
          <label className="answer-check"><input type="checkbox" checked={item.review || item.kind === 'exact'} disabled={item.kind === 'exact'} onChange={e => update(index, { review: e.target.checked })} />Exigir minha revisão antes de enviar</label>
          <button className="outline-button" type="button" onClick={() => change(items.filter((_, i) => i !== index))}>Remover orientação</button>
        </details>)}
        {!items.length && <p>Nenhuma orientação cadastrada. Escolha um modelo ou crie a sua.</p>}
        <div className="agent-draft-actions">
          <label>Começar com<select value={preset} onChange={e => setPreset(e.target.value)}><option value="custom">Orientação personalizada</option>{PRESETS.map((p, i) => <option value={i} key={p.title}>{p.title}</option>)}</select></label>
          <button type="button" className="outline-button" disabled={items.length >= 50} onClick={() => {
            const p = preset === 'custom' ? null : PRESETS[Number(preset)]
            change([...items, { id: crypto.randomUUID(), title: p?.title ?? '', situation: p?.situation ?? '', information: '', conditions: p?.conditions ?? '', kind: p?.kind ?? 'guidance', photos: [], review: true, enabled: false }])
          }}>Adicionar orientação</button>
          <button type="button" className="agent-send" disabled={!dirty || items.some(i => !i.title.trim() || i.situation.trim().length < 3 || !i.information.trim())} onClick={save}>{busy ? 'Salvando…' : 'Salvar orientações'}</button>
        </div>
      </fieldset>
      {saved && <p role="status">Orientações salvas. Valem na próxima geração.</p>}
    </>}
  </section>
}

// Pasta de fotos autorizadas: o que a IA viu em cada foto e quais podem sair.
function PhotoLibrarySection({ token, library, onChange }: { token: string; library: PhotoLibraryView | null; onChange: (view: PhotoLibraryView) => void }) {
  const [error, setError] = useState<string | null>(null)
  const [drafts, setDrafts] = useState<Record<string, string>>({})
  async function edit(photo: LibraryPhoto, changes: Partial<Pick<LibraryPhoto, 'enabled' | 'description'>>) {
    setError(null)
    try {
      onChange(await patch<PhotoLibraryView>(`agent/photos/${encodeURIComponent(photo.id)}`, token, changes))
      setDrafts(current => { const next = { ...current }; delete next[photo.id]; return next })
    } catch (e) { setError(e instanceof Error ? e.message : 'Não foi possível salvar a foto.') }
  }
  if (!library) return null
  return <details className="agent-answer photo-library" open={library.items.length === 0 || library.pending.length > 0}>
    <summary>Fotos autorizadas · {library.items.filter(p => p.enabled).length} ativadas</summary>
    <p className="real-muted">Coloque as fotos em <code>{library.folder}</code> e rode <code>make photos</code>: a IA descreve cada uma e o agente escolhe pela descrição. Só fotos desta pasta podem ser enviadas.</p>
    {library.pending.length > 0 && <p className="agent-flag" role="status"><span>Sem análise (ou alteradas): {library.pending.join(', ')}. Rode <code>make photos</code>; até lá elas não são enviadas.</span></p>}
    {error && <p className="agent-error" role="alert">{error}</p>}
    {library.items.map(photo => {
      const text = drafts[photo.id] ?? photo.description
      return <div key={photo.id} className={`library-photo ${photo.enabled ? '' : 'disabled'}`}>
        <LibraryImage id={photo.id} token={token} label={photo.description} className="library-photo-image" />
        <div>
          <strong>{photo.file}</strong>{photo.missing && <em> · arquivo não encontrado</em>}
          <label>Descrição que o agente vê<textarea value={text} rows={2} maxLength={1000} onChange={e => setDrafts(current => ({ ...current, [photo.id]: e.target.value }))} /></label>
          <div className="agent-draft-actions">
            <label className="answer-check"><input type="checkbox" checked={photo.enabled} onChange={e => edit(photo, { enabled: e.target.checked })} />Pode ser enviada</label>
            {text.trim() !== photo.description && <button type="button" className="outline-button" disabled={!text.trim()} onClick={() => edit(photo, { description: text.trim() })}>Salvar descrição</button>}
          </div>
        </div>
      </div>
    })}
  </details>
}
