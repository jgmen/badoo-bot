import { useEffect, useRef, useState } from 'react'
import { Icon, type IconName } from '../components/Icon'
import { Modal } from '../components/Modal'
import { FilterRow } from '../components/FilterRow'
import { ApiError, post, request, type FilterChoice, type FilterGroup, type GenderChoice, type LocationResult, type SearchEdits, type SearchSettings } from './api'

const GENDERS: { value: GenderChoice; label: string }[] = [
  { value: 'men', label: 'Homens' },
  { value: 'women', label: 'Mulheres' },
  { value: 'everyone', label: 'Todos' },
]

// Nomes em português para os ids do formulário do Badoo (as opções vêm do servidor).
const FILTER_TITLES: Record<string, string> = {
  verified: 'Perfil verificado', user_intention: 'Aqui para', languages: 'Idioma', height: 'Altura',
  sexuality: 'Sexualidade', relationship: 'Status de relacionamento', children: 'Filhos', drinking: 'Bebida',
  smoking: 'Cigarros', personality: 'Personalidade', zodiac: 'Signo', pet: 'Animais de estimação',
  education_level_array: 'Educação', belief: 'Religião',
}
// Listas longas de escolha única viram um select (ex.: 96 idiomas).
const LONG_LIST = 12

const isActive = (g: FilterGroup) => [...g.options, ...g.max_options].some(o => o.selected && o.id !== '-1')
const countActive = (s: SearchSettings) => s.filters.filter(isActive).length

// Monta o save. Os filtros avançados vão como lista completa dos ativos: o Badoo
// substitui a lista anterior (docs/api/commands/SERVER_SAVE_SEARCH_SETTINGS.md).
function editsFrom(s: SearchSettings, reference: SearchSettings | null, withIntention = false): SearchEdits {
  const filters: Record<string, FilterChoice> = {}
  for (const g of s.filters) {
    if (!isActive(g) || g.locked) continue
    const chosen = g.options.filter(o => o.selected).map(o => o.id)
    filters[g.id] = g.kind === 'range'
      ? { options: chosen.length ? chosen : ['-1'], max_options: g.max_options.filter(o => o.selected).map(o => o.id).slice(0, 1).concat(g.max_options.some(o => o.selected) ? [] : ['-1']), can_relax: g.can_relax }
      : { options: chosen, can_relax: g.can_relax }
  }
  const edits: SearchEdits = { gender: s.gender, age_start: s.age_start, age_end: s.age_end, filters }
  if (s.distance_km != null && s.distance_min_km != null) edits.distance_km = s.distance_km
  // A intenção é do seu próprio perfil: só vai quando mudou.
  if (withIntention || (reference && s.intention_id !== reference.intention_id)) edits.intention_id = s.intention_id ?? 0
  return edits
}

const FILTER_ICONS: Record<string, IconName> = {
  verified: 'verified', user_intention: 'intention', languages: 'languages', height: 'height',
  sexuality: 'sexuality', relationship: 'heart', children: 'children', drinking: 'drinking',
  smoking: 'smoking', personality: 'personality', zodiac: 'zodiac', pet: 'pet',
  education_level_array: 'education', belief: 'belief',
}
const FILTER_DESCRIPTIONS: Record<string, string> = {
  verified: 'Quer ter certeza que as fotos são reais?', height: 'Em busca de alguma altura em especial?',
  sexuality: 'Qual orientação sexual você busca?', user_intention: 'Que tipo de relacionamento você procura?',
  zodiac: 'Tem preferência por algum signo?', languages: 'Algum interesse por outro idioma?',
  children: 'Já tem? Quer ter? Ainda sem opinião?', pet: 'Cachorros, gatos ou outros animais?',
  smoking: 'Prefere alguém que fume ou não?', drinking: 'Prefere alguém que beba ou não?',
  education_level_array: 'Diploma ou escola da vida?', belief: 'Ter a mesma crença importa?',
  relationship: 'Qual status de relacionamento devem ter?', personality: 'Qual personalidade você prefere?',
}
const numbers = (min: number, max: number) => Array.from({ length: Math.max(0, max - min + 1) }, (_, i) => min + i)

export function SearchSettingsModal({ token, onClose, onApplied }: { token: string; onClose: () => void; onApplied: () => void }) {
  const [step, setStep] = useState('main')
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
  function updateGroup(id: string, change: (g: FilterGroup) => FilterGroup) {
    setDraft(current => current && { ...current, filters: current.filters.map(g => g.id === id ? change(g) : g) })
  }
  function toggleOption(group: FilterGroup, optionId: string) {
    updateGroup(group.id, g => ({
      ...g,
      options: g.options.map(o => g.kind === 'multi'
        ? (o.id === optionId ? { ...o, selected: !o.selected } : o)
        : { ...o, selected: o.id === optionId ? !o.selected : false }),
    }))
  }
  function chooseSingle(group: FilterGroup, optionId: string) {
    updateGroup(group.id, g => ({ ...g, options: g.options.map(o => ({ ...o, selected: o.id === optionId })) }))
  }
  function chooseRange(group: FilterGroup, side: 'options' | 'max_options', optionId: string) {
    updateGroup(group.id, g => ({ ...g, [side]: g[side].map(o => ({ ...o, selected: o.id === optionId })) }))
  }
  function clearGroup(group: FilterGroup) {
    updateGroup(group.id, g => ({ ...g, options: g.options.map(o => ({ ...o, selected: false })), max_options: g.max_options.map(o => ({ ...o, selected: false })) }))
  }

  const active = draft ? countActive(draft) : 0
  const limit = draft?.max_filters ?? null
  const full = limit != null && active >= limit

  const group = draft?.filters.find(g => step === `group:${g.id}`)
  const groupTitle = group ? FILTER_TITLES[group.id] ?? group.title : ''
  const blocked = !!group && (group.locked || (full && !isActive(group)))
  const heading = group ? groupTitle : ({ main: 'Filtros de busca', age: 'Faixa etária', distance: 'Distância (km)', gender: 'Mostrar', advanced: 'Mais opções', location: 'Localização', intention: 'Estou aqui para' }[step] ?? 'Filtros de busca')
  const back = () => setStep(group ? 'advanced' : 'main')
  const groupValue = (g: FilterGroup) => [...g.options, ...g.max_options].filter(o => o.selected && o.id !== '-1').map(o => o.label).join(', ')

  return <Modal title="Filtros de busca" heading={heading} onBack={step === 'main' ? undefined : back} onClose={onClose} className={`real-filter-modal filter-sheet ${step === 'advanced' ? 'filter-sheet-advanced' : ''}`}>
    {loading && <div className="real-loading" role="status"><span className="real-spinner" />Lendo seus filtros…</div>}
    {error && <div className="real-error" role="alert"><p>{error.message}</p></div>}
    {draft && <div className="filter-stage" key={step}>
      {step === 'main' && <>
        <div className="filter-rows">
          <FilterRow title="Mostrar" value={GENDERS.find(o => o.value === draft.gender)?.label} onClick={() => setStep('gender')} />
          <FilterRow title="Faixa etária" value={`${draft.age_start} – ${draft.age_end}`} onClick={() => setStep('age')} />
          {draft.distance_km != null && draft.distance_min_km != null && draft.distance_max_km != null && <FilterRow title="Distância (km)" value={String(draft.distance_km)} onClick={() => setStep('distance')} />}
          <FilterRow title="Localização" value={draft.location_name ?? undefined} onClick={() => setStep('location')} />
          {!!draft.filters.length && <FilterRow title="Mais opções" value={active ? `${active} selecionados` : undefined} onClick={() => setStep('advanced')} />}
        </div>
        <div className="filter-extra-rows">
          {!!draft.intentions.length && <FilterRow title="Estou aqui para" value={draft.intentions.find(o => o.id === draft.intention_id)?.label ?? 'Sem preferência'} onClick={() => setStep('intention')} />}
        </div>
      </>}
      {step === 'gender' && <div className="filter-options" role="radiogroup" aria-label="Mostrar">{GENDERS.map(option => <button key={option.value} type="button" role="radio" aria-checked={draft.gender === option.value} className="filter-option" onClick={() => patch({ gender: option.value })}><span>{option.label}</span><span className="filter-radio" /></button>)}</div>}
      {step === 'age' && <div className="filter-fields real-range-selects">
        <label className="real-field"><span>Mínimo</span><select aria-label="Idade mínima" value={draft.age_start} onChange={e => patch({ age_start: Number(e.target.value) })}>{numbers(draft.age_min, draft.age_end - draft.age_min_range).map(n => <option key={n} value={n}>{n}</option>)}</select></label>
        <label className="real-field"><span>Máximo</span><select aria-label="Idade máxima" value={draft.age_end} onChange={e => patch({ age_end: Number(e.target.value) })}>{numbers(draft.age_start + draft.age_min_range, draft.age_max).map(n => <option key={n} value={n}>{n}</option>)}</select></label>
      </div>}
      {step === 'distance' && draft.distance_km != null && <div className="filter-fields"><p className="filter-help">Qual é a distância máxima da sua busca?</p><label className="real-field"><span className="sr-only">Distância máxima em km</span><select aria-label="Distância máxima em km" value={draft.distance_km} onChange={e => patch({ distance_km: Number(e.target.value) })}>{numbers(draft.distance_min_km ?? 1, draft.distance_max_km ?? 160).map(n => <option key={n} value={n}>{n} km</option>)}</select></label></div>}
      {step === 'intention' && <div className="filter-fields"><p className="filter-help">Esta é a intenção exibida no seu próprio perfil.</p><label className="real-field"><span>Estou aqui para</span><select value={draft.intention_id ?? 0} onChange={e => patch({ intention_id: Number(e.target.value) })}><option value={0}>Sem preferência</option>{draft.intentions.map(o => <option key={o.id} value={o.id}>{o.label}</option>)}</select></label></div>}
      {step === 'location' && <div className="filter-fields real-location-field">
        <p>Localização atual{draft.location_name && <strong> · {draft.location_name}</strong>}</p>
        <div className="real-location-search"><input aria-label="Buscar outra cidade" value={locQuery} placeholder="Buscar outra cidade" onChange={e => setLocQuery(e.target.value)} onKeyDown={e => { if (e.key === 'Enter') { e.preventDefault(); void searchLocations() } }} /><button type="button" className="outline-button" disabled={locBusy || !locQuery.trim()} onClick={searchLocations}>{locBusy ? '…' : 'Buscar'}</button></div>
        {locResults && (locResults.length ? <ul className="real-location-results">{locResults.map(city => <li key={city.city_id}><button type="button" disabled={locBusy} onClick={() => chooseLocation(city)}><Icon name="nearby" size={16} />{city.label}</button></li>)}</ul> : <p className="real-muted">Nenhuma cidade encontrada.</p>)}
        <p className="filter-help">Escolher uma cidade altera imediatamente a localização da sua conta no Badoo.</p>
      </div>}
      {step === 'advanced' && <>
        <div className="filter-advanced-intro">{limit != null
          ? <><p>Escolha até {limit} filtros ao mesmo tempo.</p><span className={`real-filter-quota ${full ? 'full' : ''}`} aria-label={`${active} de ${limit} filtros avançados ativos`}>{active}/{limit}</span></>
          : <><p>Combine quantos filtros quiser.</p><span className="real-filter-quota" aria-label={`${active} filtros avançados ativos`}>{active} {active === 1 ? 'ativo' : 'ativos'}</span></>}</div>
        {[
          { title: 'Popular', ids: ['verified', 'height', 'sexuality', 'user_intention', 'zodiac', 'languages'] },
          { title: 'Estilo de vida', ids: ['children', 'pet', 'smoking', 'drinking', 'education_level_array', 'belief', 'relationship'] },
          { title: 'Personalidade', ids: ['personality'] },
          { title: 'Outras opções', ids: draft.filters.filter(g => !FILTER_ICONS[g.id]).map(g => g.id) },
        ].map(section => {
          const groups = section.ids.map(id => draft.filters.find(g => g.id === id)).filter((g): g is FilterGroup => !!g)
          return groups.length > 0 && <section className="filter-category" key={section.title}><h3>{section.title}</h3>{groups.map(g => <FilterRow key={g.id} title={FILTER_TITLES[g.id] ?? g.title} description={groupValue(g) || FILTER_DESCRIPTIONS[g.id] || 'Escolha suas preferências'} icon={FILTER_ICONS[g.id] ?? 'filter'} value={g.locked ? 'Premium' : undefined} onClick={() => setStep(`group:${g.id}`)} />)}</section>
        })}
        <p className="filter-help filter-advanced-note">Você decide se quer ver outras pessoas quando suas opções acabarem, em cada filtro.</p>
      </>}
      {group && <div className="filter-fields">
        <div className="filter-group-intro"><p className="filter-help">{FILTER_DESCRIPTIONS[group.id] ?? group.title}</p>{isActive(group) && <button type="button" className="text-button" aria-label={`Limpar ${groupTitle}`} onClick={() => clearGroup(group)}>Limpar</button>}</div>
        {blocked && <p className="filter-help">{group.locked ? 'Este filtro requer Badoo Premium.' : 'Limpe um filtro ativo para escolher outro.'}</p>}
        {group.kind === 'range' ? <div className="real-range-selects">
          <label className="real-field"><span>Mínimo</span><select aria-label={`${groupTitle}: mínimo`} disabled={blocked} value={group.options.find(o => o.selected)?.id ?? '-1'} onChange={e => chooseRange(group, 'options', e.target.value)}>{group.options.map(o => <option key={o.id} value={o.id}>{o.id === '-1' ? 'Sem mínimo' : o.label}</option>)}</select></label>
          <label className="real-field"><span>Máximo</span><select aria-label={`${groupTitle}: máximo`} disabled={blocked} value={group.max_options.find(o => o.selected)?.id ?? '-1'} onChange={e => chooseRange(group, 'max_options', e.target.value)}>{group.max_options.map(o => <option key={o.id} value={o.id}>{o.id === '-1' ? 'Sem máximo' : o.label}</option>)}</select></label>
        </div> : group.kind === 'single' && group.options.length > LONG_LIST
          ? <label className="real-field"><span>{groupTitle}</span><select aria-label={groupTitle} disabled={blocked} value={group.options.find(o => o.selected)?.id ?? ''} onChange={e => e.target.value ? chooseSingle(group, e.target.value) : clearGroup(group)}><option value="">Qualquer</option>{group.options.map(o => <option key={o.id} value={o.id}>{o.label}</option>)}</select></label>
          : <div className="filter-options" role={group.kind === 'single' ? 'radiogroup' : 'group'} aria-label={groupTitle}>{group.options.map(option => <button key={option.id} type="button" role={group.kind === 'single' ? 'radio' : undefined} aria-checked={group.kind === 'single' ? option.selected : undefined} aria-pressed={group.kind === 'multi' ? option.selected : undefined} className={`filter-option ${group.kind === 'multi' ? 'filter-option-multi' : ''}`} disabled={blocked} onClick={() => toggleOption(group, option.id)}><span>{option.label}</span><span className="filter-radio" /></button>)}</div>}
        {isActive(group) && <label className="real-relax"><span><strong>Ver outras pessoas se minhas opções acabarem</strong><small>Vamos te mostrar um pouco mais além</small></span><input type="checkbox" checked={group.can_relax} onChange={e => updateGroup(group.id, g => ({ ...g, can_relax: e.target.checked }))} /></label>}
      </div>}
      <div className="filter-footer">
        {step === 'main' || step === 'advanced' ? <>
          <button className="primary-button" disabled={!!saving || locBusy} onClick={() => save(editsFrom(draft, original.current), 'apply')}>{saving === 'apply' ? 'Aplicando…' : 'Aplicar filtros'}</button>
          <button className="text-button filter-restore" disabled={!!saving || locBusy} onClick={() => original.current && save(editsFrom(original.current, null, true), 'restore')}>{saving === 'restore' ? 'Restaurando…' : 'Restaurar'}</button>
        </> : <button className="primary-button" disabled={!!saving || locBusy} onClick={back}>Definir</button>}
      </div>
    </div>}
  </Modal>
}
