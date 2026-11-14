import { useEffect, useState } from 'react'
import { Icon } from '../components/Icon'
import { Modal } from '../components/Modal'
import type { Photo } from './api'

export function RemoteImage({ url, label, className = '' }: { url: string | null; label: string; className?: string }) {
  const [failed, setFailed] = useState(false)
  useEffect(() => setFailed(false), [url])
  return url && !failed
    ? <img className={className} src={url} alt={label} loading="lazy" referrerPolicy="no-referrer" onError={() => setFailed(true)} />
    : <span className={`real-photo-placeholder ${className}`} role="img" aria-label={`${label}, indisponível`}><Icon name="person" size={40} /></span>
}

export function PhotoGallery({ photos, initial = 0, onClose }: { photos: Photo[]; initial?: number; onClose: () => void }) {
  const [index, setIndex] = useState(Math.min(initial, Math.max(0, photos.length - 1)))
  useEffect(() => {
    function onKey(event: KeyboardEvent) {
      if (event.key === 'ArrowLeft') setIndex(value => Math.max(0, value - 1))
      if (event.key === 'ArrowRight') setIndex(value => Math.min(photos.length - 1, value + 1))
    }
    document.addEventListener('keydown', onKey)
    return () => document.removeEventListener('keydown', onKey)
  }, [photos.length])
  return <Modal title="Galeria de fotos" onClose={onClose} className="real-gallery-modal">
    {photos[index] && <div className="real-gallery-image"><RemoteImage url={photos[index].url} label={`Foto ${index + 1} de ${photos.length}`} /></div>}
    <div className="real-gallery-controls"><button className="outline-button" disabled={index === 0} onClick={() => setIndex(value => value - 1)}>Anterior</button><span>{index + 1} / {photos.length}</span><button className="outline-button" disabled={index >= photos.length - 1} onClick={() => setIndex(value => value + 1)}>Próxima</button></div>
  </Modal>
}
