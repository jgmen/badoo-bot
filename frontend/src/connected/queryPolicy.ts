// Tempo mínimo entre consultas ao voltar à tela; não são timers de polling.
export function freshFor(path: string): number {
  const resource = path.split('?')[0]
  if (resource === 'me') return 10 * 60_000
  if (resource === 'encounters') return 5 * 60_000
  if (resource === 'nearby') return 2 * 60_000
  if (resource === 'likes' || resource === 'likes-quota') return 30_000
  if (resource === 'connections' || resource.startsWith('drafts')) return 15_000
  if (resource === 'messages') return 5_000
  if (resource === 'agent/settings' || resource === 'agent/prompts') return 5 * 60_000
  if (resource.startsWith('agent/')) return 60_000
  return 30_000
}
