import type { Person } from './api'

/** Usa somente fotos já recebidas para o mesmo id; não altera URLs nem faz consultas. */
export function preferAvailablePhoto(person: Person, known: readonly Person[]): Person {
  if (!person.blurred && person.image_url) return person
  const clear = known.find(candidate => candidate.id === person.id && !candidate.blurred && !!candidate.image_url)
  if (!clear) return person
  return { ...person, image_url: clear.image_url, photos: clear.photos, age: person.age ?? clear.age, blurred: false }
}

export function likesLocation(person: Person): string | null {
  return person.city || person.details.find(detail => /^(localiza[cç][aã]o|cidade)$/i.test(detail.name))?.value || null
}
