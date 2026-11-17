import { useEffect, useRef, type ReactNode } from 'react'
import { Icon } from './Icon'

const openModals: HTMLElement[] = []
function updateModalLayers() {
  openModals.forEach((root, index) => { root.parentElement!.inert = index !== openModals.length - 1 })
}
const inertLocks = new WeakMap<HTMLElement, { count: number; previous: boolean }>()

function lockBackground(overlay: HTMLElement) {
  const locked: HTMLElement[] = []
  let current: HTMLElement = overlay
  while (current.parentElement) {
    for (const sibling of current.parentElement.children) {
      if (sibling === current || !(sibling instanceof HTMLElement) || sibling.classList.contains('modal-overlay')) continue
      const lock = inertLocks.get(sibling) ?? { count: 0, previous: sibling.inert }
      lock.count += 1
      inertLocks.set(sibling, lock)
      sibling.inert = true
      locked.push(sibling)
    }
    current = current.parentElement
    if (current === document.body) break
  }
  return () => {
    for (const element of locked) {
      const lock = inertLocks.get(element)
      if (!lock) continue
      lock.count -= 1
      if (lock.count === 0) {
        element.inert = lock.previous
        inertLocks.delete(element)
      }
    }
  }
}

export function Modal({ title, children, onClose, className = '', heading, onBack }: { title: string; heading?: string; onBack?: () => void; children: ReactNode; onClose: () => void; className?: string }) {
  const panel = useRef<HTMLDivElement>(null)
  const previousHeading = useRef(heading)
  useEffect(() => {
    if (previousHeading.current !== heading) {
      previousHeading.current = heading
      panel.current?.querySelector<HTMLElement>('h2')?.focus({ preventScroll: true })
    }
  }, [heading])
  const closeRef = useRef(onClose)
  closeRef.current = onClose
  useEffect(() => {
    const root = panel.current
    if (!root) return
    const previous = document.activeElement instanceof HTMLElement ? document.activeElement : null
    const releaseBackground = lockBackground(root.parentElement!)
    openModals.push(root)
    updateModalLayers()
    const focusable = () => [...root.querySelectorAll<HTMLElement>('button, input, select, textarea, a[href], [tabindex]:not([tabindex="-1"])')]
      .filter(el => !el.matches(':disabled') && !el.closest('[inert]') && el.getClientRects().length > 0)
    ;(focusable()[0] ?? root).focus({ preventScroll: true })
    const onKey = (event: KeyboardEvent) => {
      if (openModals.at(-1) !== root || event.defaultPrevented) return
      if (event.key === 'Escape') {
        event.preventDefault()
        closeRef.current()
      }
      if (event.key === 'Tab') {
        const items = focusable()
        const index = items.indexOf(document.activeElement as HTMLElement)
        if (!items.length) { event.preventDefault(); root.focus(); return }
        if (index < 0 || (!event.shiftKey && index === items.length - 1) || (event.shiftKey && index === 0)) {
          event.preventDefault()
          items[event.shiftKey ? items.length - 1 : 0].focus()
        }
      }
    }
    document.addEventListener('keydown', onKey)
    return () => {
      document.removeEventListener('keydown', onKey)
      const index = openModals.indexOf(root)
      if (index >= 0) openModals.splice(index, 1)
      updateModalLayers()
      releaseBackground()
      if (previous?.isConnected && !previous.closest('[inert]')) previous.focus({ preventScroll: true })
    }
  }, [])
  return <div className="modal-overlay" onMouseDown={e => { if (e.target === e.currentTarget) onClose() }}>
    <div className={`modal ${className}`} role="dialog" aria-modal="true" aria-label={title} tabIndex={-1} ref={panel}>
      <div className="modal-heading">{onBack && <button className="icon-button modal-back" aria-label="Voltar" onClick={onBack}><Icon name="back" size={22} /></button>}<h2 tabIndex={-1}>{heading ?? title}</h2><button className="icon-button" aria-label="Fechar" onClick={onClose}><Icon name="close" /></button></div>
      {children}
    </div>
  </div>
}
