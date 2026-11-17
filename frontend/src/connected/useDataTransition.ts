import { useEffect, useRef, type RefObject } from 'react'
import { sameData } from './cache'

/** Anima dados alterados sem remontar campos, perder foco ou reiniciar imagens. */
export function useDataTransition(ref: RefObject<HTMLElement | null>, data: unknown, resource: string) {
  const previous = useRef(new Map([[resource, data]]))
  useEffect(() => {
    if (!previous.current.has(resource)) {
      previous.current.set(resource, data)
      return
    }
    if (!data || sameData(previous.current.get(resource), data)) return
    previous.current.set(resource, data)
    if (!ref.current || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
    const animation = ref.current.animate([
      { opacity: 0.7, transform: 'translateY(6px)' },
      { opacity: 1, transform: 'translateY(0)' },
    ], { duration: 220, easing: 'cubic-bezier(.2,.7,.2,1)' })
    return () => animation.cancel()
  }, [ref, data, resource])
}
