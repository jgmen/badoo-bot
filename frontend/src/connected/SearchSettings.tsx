import { useEffect, useRef, useState } from 'react'
import { Icon } from '../components/Icon'
import { Modal } from '../components/Modal'
import { ApiError, post, request, type FilterGroup, type GenderChoice, type LocationResult, type SearchEdits, type SearchSettings } from './api'

const GENDERS: { value: GenderChoice; label: string }[] = [
  { value: 'men', label: 'Homens' },
  { value: 'women', label: 'Mulheres' },
  { value: 'everyone', label: 'Todos' },
]

// Monta o conjunto de alterações a partir do estado atual do formulário. Filtros
// bloqueados por premium nunca são enviados (o servidor os recusaria).
function editsFrom(s: SearchSettings): SearchEdits {
  return {
    gender: s.gender,
    age_start: s.age_start,
    age_end: s.age_end,
    intention_id: s.intention_id ?? 0,
    // Distância e filtros estendidos não são enviados: testei ao vivo e o Badoo
    // só os aplica no Premium (no grátis salvam sem efeito, e a distância reverte).
  }
}

export function SearchSettingsModal({ token, onClose, onApplied }: { token: string; onClose: () => void; onApplied: () => void }) {
  const [draft, setDraft] = useState<SearchSettings | null>(null)
  const original = useRef<SearchSettings | null>(null)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState<'apply' | 'restore' | null>(null)
  const [error, setError] = useState<Error | null>(null)
  const [locQuery, setLocQuery] = useState('')
  const [locResults, setLocResults] = useState<LocationResult[] | null>(null)
  const [locBusy, setLocBusy] = useState(false)

  async function searchLocations() {
    const q = locQuery.trim()
    if (!q || locBusy) return
    setLocBusy(true); setError(null)
    try {
      const data = await request<{ items: LocationResult[] }>(`locations?q=${encodeURIComponent(q)}`, token)
      setLocResults(data.items)
    } catch (reason) {
      setError(reason instanceof Error ? reason : new ApiError('REQUEST_FAILED', 'Não foi possível buscar cidades.'))
    } finally {
      setLocBusy(false)
    }
  }

  async function chooseLocation(city: LocationResult) {
    if (locBusy) return
    setLocBusy(true); setError(null)
    try {
      const updated = await post<SearchSettings>('location', token, { city_id: city.city_id })
      original.current = structuredClone(updated)
      setDraft(updated)
      setLocResults(null); setLocQuery('')
      onApplied()
    } catch (reason) {
      setError(reason instanceof Error ? reason : new ApiError('REQUEST_FAILED', 'Não foi possível mudar a localização.'))
    } finally {
      setLocBusy(false)
    }
  }

  useEffect(() => {
    const controller = new AbortController()
    request<SearchSettings>('search-settings', token, controller.signal)
      .then(data => { if (!controller.signal.aborted) { original.current = structuredClone(data); setDraft(data) } })
      .catch(reason => { if (!controller.signal.aborted) setError(reason instanceof Error ? reason : new Error('Não foi possível ler os filtros.')) })
      .finally(() => { if (!controller.signal.aborted) setLoading(false) })
    return () => controller.abort()
  }, [token])

  async function save(edits: SearchEdits, mode: 'apply' | 'restore') {
    if (saving) return
    setSaving(mode); setError(null)
    try {
      const updated = await post<SearchSettings>('search-settings', token, edits)
      original.current = structuredClone(updated)
      setDraft(updated)
      onApplied()
      if (mode === 'apply') onClose()
    } catch (reason) {
      setError(reason instanceof Error ? reason : new ApiError('REQUEST_FAILED', 'Não foi possível salvar os filtros.'))
    } finally {
      setSaving(null)
    }
  }

  function patch(next: Partial<SearchSettings>) {
    setDraft(current => current && { ...current, ...next })
  }
  function toggleOption(group: FilterGroup, optionId: string) {
    patch({
      filters: draft!.filters.map(g => g.id !== group.id ? g : {
        ...g,
        options: g.options.map(o => {
          if (g.multi) return o.id === optionId ? { ...o, selected: !o.selected } : o
          return { ...o, selected: o.id === optionId ? !o.selected : false }
        }),
      }),
    })
  }

  return <Modal title="Filtros de busca" onClose={onClose} className="real-filter-modal">
    {loading && <div className="real-loading" role="status"><span className="real-spinner" />Lendo seus filtros…</div>}
    {error && <div className="real-error" role="alert"><p>{error.message}</p></div>}
    {draft && <>
      <div className="real-filter-body">
        <div className="real-field real-location-field">
          <span>Localização {draft.location_name && <strong>· {draft.location_name}</strong>}</span>
          <div className="real-location-search">
            <input value={locQuery} placeholder="Buscar outra cidade" onChange={e => setLocQuery(e.target.value)} onKeyDown={e => { if (e.key === 'Enter') { e.preventDefault(); void searchLocations() } }} />
            <button type="button" className="outline-button" disabled={locBusy || !locQuery.trim()} onClick={searchLocations}>{locBusy ? '…' : 'Buscar'}</button>
          </div>
          {locResults && (locResults.length ? <ul className="real-location-results">{locResults.map(city => (
            <li key={city.city_id}><button type="button" disabled={locBusy} onClick={() => chooseLocation(city)}><Icon name="nearby" size={16} />{city.label}</button></li>
          ))}</ul> : <p className="real-muted">Nenhuma cidade encontrada.</p>)}
          <p className="real-location-warn"><Icon name="info" size={14} /> Mudar a cidade altera sua localização real na Badoo: as outras pessoas passam a te ver ali. Pode violar os termos e limitar a conta.</p>
        </div>
        <div className="real-field"><span>Mostrar</span>
          <div className="chips real-filter-chips">{GENDERS.map(option => (
            <button key={option.value} type="button" className={draft.gender === option.value ? 'on' : ''} aria-pressed={draft.gender === option.value} onClick={() => patch({ gender: option.value })}>{option.label}</button>
          ))}</div>
        </div>
        <div className="real-field">
          <span>Idade: {draft.age_start} – {draft.age_end}</span>
          <div className="real-range-pair">
            <input type="range" aria-label="Idade mínima" min={draft.age_min} max={draft.age_max} value={draft.age_start} onChange={e => patch({ age_start: Math.min(Number(e.target.value), draft.age_end - draft.age_min_range) })} />
            <input type="range" aria-label="Idade máxima" min={draft.age_min} max={draft.age_max} value={draft.age_end} onChange={e => patch({ age_end: Math.max(Number(e.target.value), draft.age_start + draft.age_min_range) })} />
          </div>
        </div>
        {draft.intentions.length > 0 && <label className="real-field"><span>Estou aqui para</span>
          <select value={draft.intention_id ?? 0} onChange={e => patch({ intention_id: Number(e.target.value) })}>
            <option value={0}>Sem preferência</option>
            {draft.intentions.map(option => <option key={option.id} value={option.id}>{option.label}</option>)}
          </select>
        </label>}
        {(draft.distances.length > 0 || draft.filters.length > 0) && <div className="real-premium-section">
          <div className="real-premium-head"><Icon name="lock" size={15} /><span>Filtros avançados · Badoo Premium</span></div>
          <p className="real-muted">Testei estes filtros ao vivo: no plano grátis o Badoo os aceita mas <strong>não os aplica</strong> na busca (filtrei por idioma e o resultado não mudou). Ficam aqui como referência; só têm efeito com Premium.</p>
          {draft.distances.length > 0 && <label className="real-field"><span>Distância</span>
            <select value={draft.distance_value ?? ''} disabled aria-disabled="true">
              {draft.distances.map(option => <option key={option.value} value={option.value}>{option.label}</option>)}
            </select>
          </label>}
          {draft.filters.map(group => (
            <div className="real-field" key={group.id}>
              <span>{group.title}</span>
              <div className="chips real-filter-chips">{group.options.map(option => (
                <button key={option.id} type="button" className={option.selected ? 'on' : ''} aria-pressed={option.selected} disabled onClick={() => toggleOption(group, option.id)}>{option.label}</button>
              ))}</div>
            </div>
          ))}
        </div>}
      </div>
      <div className="real-filter-actions">
        <button className="outline-button" disabled={!!saving} onClick={() => original.current && save(editsFrom(original.current), 'restore')}>{saving === 'restore' ? 'Restaurando…' : 'Restaurar'}</button>
        <button className="primary-button" disabled={!!saving} onClick={() => save(editsFrom(draft), 'apply')}>{saving === 'apply' ? 'Aplicando…' : 'Aplicar e buscar'}</button>
      </div>
      <p className="real-list-note">No plano grátis, o que de fato filtra Encontros e Por perto é gênero, idade e localização. Aplicar salva no Badoo (reversível) e recarrega a lista. “Restaurar” volta ao estado de quando você abriu.</p>
    </>}
  </Modal>
}
