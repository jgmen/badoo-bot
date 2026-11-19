import { useEffect, useState } from 'react'
import { Icon } from '../components/Icon'

// Foto da pasta de fotos autorizadas. Vem do backend com a chave de acesso,
// então não dá para usar a URL direto no <img>.
export function LibraryImage({ id, token, label, className = '' }: { id: string; token: string; label: string; className?: string }) {
  const [src, setSrc] = useState<string | null>(null)
  const [failed, setFailed] = useState(false)
  useEffect(() => {
    const controller = new AbortController()
    let url: string | null = null
    setSrc(null); setFailed(false)
    fetch(`/api/v1/agent/photos/${encodeURIComponent(id)}/image`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
      cache: 'no-store', redirect: 'error', signal: controller.signal,
    }).then(response => {
      if (!response.ok) throw new Error('indisponível')
      return response.blob()
    }).then(blob => {
      url = URL.createObjectURL(blob)
      setSrc(url)
    }).catch(() => { if (!controller.signal.aborted) setFailed(true) })
    return () => { controller.abort(); if (url) URL.revokeObjectURL(url) }
  }, [id, token])
  return src && !failed
    ? <img className={className} src={src} alt={label} />
    : <span className={`real-photo-placeholder ${className}`} role="img" aria-label={failed ? `${label}, indisponível` : label}><Icon name="person" size={28} /></span>
}
