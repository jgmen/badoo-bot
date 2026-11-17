import type { ReactNode } from 'react'
import { Icon, type IconName } from '../components/Icon'
import { RemoteImage } from './PhotoGallery'
import type { Person } from './api'

export function Picture({ person, className = '' }: { person: Person; className?: string }) {
  return <RemoteImage url={person.image_url} label={`Foto de ${person.name}`} className={className} />
}

export function Identity({ person }: { person: Person }) {
  return <>
    <h2><span className="profile-identity-name">{person.name}{person.age != null && `, ${person.age}`}</span>{person.verified && <span className="verified" title="Foto verificada"><Icon name="verified" size={16} /></span>}</h2>
    {(person.city || person.distance) && <p className="real-location"><Icon name="nearby" size={17} />{[...new Set([person.city, person.distance].filter(Boolean))].join(' · ')}</p>}
    {person.status && <p className="real-muted">{person.status}</p>}
  </>
}

const DETAIL_ICONS: [RegExp, IconName][] = [
  [/cigar|fum/, 'smoking'], [/bebida|álcool|alcool/, 'drinking'], [/altura/, 'height'],
  [/sexualidade/, 'sexuality'], [/filhos/, 'children'], [/idioma|fala|língua/, 'languages'],
  [/signo/, 'zodiac'], [/animais|pets?$/, 'pet'], [/educa|escolar/, 'education'],
  [/religi|crença/, 'belief'], [/civil|relacionamento/, 'heart'], [/personalidade/, 'personality'],
  [/localiza|cidade/, 'nearby'],
]

export function Details({ person, showIdentity = true, own = false }: { person: Person; showIdentity?: boolean; own?: boolean }) {
  return <div className={`real-details ${showIdentity ? 'with-identity' : ''}`}>
    {showIdentity && <Identity person={person} />}
    {person.intention && <section className="real-intention"><h3>{own ? 'Estou aqui para' : `${person.name} está aqui para`}</h3><p><Icon name="chat" size={28} />{person.intention}</p></section>}
    {person.about && <section><h3>Sobre mim</h3><p className="real-about">{person.about}</p></section>}
    {person.interests.length > 0 && <section><h3>Interesses</h3><div className="chips interests">{person.interests.map((interest, i) => <span key={`${interest}-${i}`}>{interest}</span>)}</div></section>}
    {person.languages.length > 0 && <section><h3>Idiomas</h3><div className="chips interests">{person.languages.map((lang, i) => <span key={`${lang}-${i}`}>{lang}</span>)}</div></section>}
    {person.details.length > 0 && <section><h3>Informações de {person.name}</h3><dl className="real-detail-list">{person.details.map((detail, i) => {
      const icon = DETAIL_ICONS.find(([pattern]) => pattern.test(detail.name.toLocaleLowerCase('pt-BR')))?.[1]
      return <div key={`${detail.name}-${i}`} title={`${detail.name}: ${detail.value}`}><dt className={icon ? 'sr-only' : undefined}>{detail.name}</dt><dd>{icon && <Icon name={icon} size={16} />}{detail.value}</dd></div>
    })}</dl></section>}
  </div>
}

/** Mesmo perfil detalhado em Encontros e nos cards abertos das outras abas. */
export function ProfileCard({ person, className = '', onPhoto, onDetails, children }: {
  person: Person; className?: string; onPhoto?: () => void; onDetails?: () => void; children?: ReactNode;
}) {
  return <article className={`person-profile-card ${className}`} data-person-id={person.id}>
    <button className="profile-card-photo" aria-label={`Ver fotos de ${person.name}`} disabled={!onPhoto} onClick={onPhoto}><Picture person={person} /></button>
    <div className="profile-card-body">
      <div className="profile-card-heading"><div className="profile-card-identity"><Identity person={person} /></div>{onDetails && <button className="icon-button" aria-label={`Ver dados de ${person.name}`} onClick={onDetails}><Icon name="more" size={24} /></button>}</div>
      <Details person={person} showIdentity={false} />
    </div>
    {children}
  </article>
}
