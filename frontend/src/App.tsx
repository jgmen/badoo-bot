import { useEffect, useState } from 'react'
import { ConnectedApp } from './connected/ConnectedApp'
import { LoadingState } from './components/LoadingState'
import './connected/connected.css'
import { clearCache } from './connected/cache'

export default function App() {
  // 'checking': confere se o navegador já tem sessão lembrada (cookie HttpOnly).
  const [mode, setMode] = useState<'checking' | 'connect' | 'remembered'>('checking')
  useEffect(() => {
    const controller = new AbortController()
    fetch('/api/v1/status', { headers: { Accept: 'application/json' }, cache: 'no-store', signal: controller.signal })
      .then(async response => {
        const status = response.ok ? await response.json() : null
        if (controller.signal.aborted) return
        if (!status?.configured || status.paused) clearCache()
        setMode(status?.configured && !status.paused ? 'remembered' : 'connect')
      })
      .catch(() => { if (!controller.signal.aborted) setMode('connect') })
    return () => controller.abort()
  }, [])
  if (mode === 'checking') return <div className="app-shell" aria-busy="true"><LoadingState label="Carregando sua sessão…" layout="profile" /></div>
  return <ConnectedApp remembered={mode === 'remembered'} onDisconnect={() => setMode('connect')} />
}
