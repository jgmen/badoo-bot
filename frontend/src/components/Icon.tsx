import type { CSSProperties } from 'react'
import { badooIcons } from './BadooIcons'

const paths = {
  gauge: 'M4 18a9 9 0 1 1 16 0M12 14l5-5M8 21h8',
  cards: 'm11 3 8 2a2 2 0 0 1 1.5 2.5l-3 12a2 2 0 0 1-2.5 1.5l-8-2a2 2 0 0 1-1.5-2.5l3-12A2 2 0 0 1 11 3ZM5 5 3 6a2 2 0 0 0-1 2.5l4 11A2 2 0 0 0 8.5 21',
  person: 'M20 22H4v-3a6 6 0 0 1 6-6h4a6 6 0 0 1 6 6v3ZM17 6a5 5 0 1 1-10 0 5 5 0 0 1 10 0Z',
  leaf: 'M20 3C9 1 3 7 6 14c3 5 12 6 14-11ZM3 21 15 9M9 16l-1-5M12 13l5 1',

  heart: 'M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1.1-1.1a5.5 5.5 0 0 0-7.8 7.8L12 21l8.8-8.6a5.5 5.5 0 0 0 0-7.8Z',
  nearby: 'M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 1 1 16 0ZM15 10a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z',
  chat: 'M21 11.5a9 9 0 0 1-9.5 9A10 10 0 0 1 7 19.4L3 21l1.6-4A9.5 9.5 0 1 1 21 11.5ZM8 11h.01M12 11h.01M16 11h.01',
  visitors: 'M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M16 3a4 4 0 0 1 0 8M22 21v-2a4 4 0 0 0-3-3.9M13 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0Z',
  settings: 'M9 4 10 2h4l1 2 2 .9 2.2-.1 2 3.4-1.2 1.9v2.3l1.2 1.9-2 3.5-2.2-.1-2 1L14 22h-4l-1-2.3-2-1-2.2.1-2-3.5L4 13.4v-2.3L2.8 9.2l2-3.4L7 5.9 9 4ZM16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0Z',
  close: 'm6 6 12 12M6 18 18 6',
  check: 'm5 12 4 4L19 6',
  chevron: 'm9 5 7 7-7 7',
  back: 'm15 5-7 7 7 7',
  arrow: 'M5 12h14m-6-6 6 6-6 6',
  filter: 'M4 7h16M4 17h16M9 4v6M15 14v6',
  search: 'm21 21-5.2-5.2M18 10a8 8 0 1 1-16 0 8 8 0 0 1 16 0Z',
  star: 'm12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8-6.2-3.2L5.8 21 7 14.2 2 9.3l6.9-1L12 2Z',
  undo: 'M3 10h12a6 6 0 0 1 0 12M3 10l5-5M3 10l5 5',
  flash: 'm13 2-9 12h7l-1 8 10-12h-7l1-8Z',
  verified: 'm12 2 3 2 3.5.5.5 3.5 2 3-2 3-.5 3.5-3.5.5-3 2-3-2-3.5-.5L4 14l-2-3 2-3 .5-3.5L8 4l4-2Zm-4 9 3 3 5-5',
  more: 'M5 12h.01M12 12h.01M19 12h.01',
  info: 'M12 11v6M12 7h.01M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0Z',
  lock: 'M6 10h12v11H6V10Zm3 0V6a3 3 0 0 1 6 0v4',
  crown: 'm2 6 5 4 5-7 5 7 5-4-3 14H5L2 6ZM5 16h14',
  send: 'm22 2-7 20-4-9-9-4L22 2ZM22 2 11 13',
  smile: 'M8 14s1 3 4 3 4-3 4-3M8 8h.01M16 8h.01M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0Z',
  attach: 'm8 12 6-6a3 3 0 0 1 4 4l-8 8a5 5 0 0 1-7-7l9-9',
  gift: 'M3 8h18v4H3V8Zm2 4v9h14v-9M12 8v13M12 8H8a3 3 0 1 1 3-3l1 3Zm0 0h4a3 3 0 1 0-3-3l-1 3Z',
  edit: 'm16 3 5 5M4 16 16 4a3.5 3.5 0 0 1 5 5L9 21H4v-5Z',
  camera: 'M4 6h4l2-3h4l2 3h4a2 2 0 0 1 2 2v11H2V8a2 2 0 0 1 2-2Zm12 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0Z',
  globe: 'M2 12h20M12 2a20 20 0 0 1 0 20 20 20 0 0 1 0-20ZM22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0Z',
  menu: 'M4 6h16M4 12h16M4 18h16',
  bell: 'M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9ZM10 21h4',
  eye: 'M2 12s3-7 10-7 10 7 10 7-3 7-10 7S2 12 2 12Zm13 0a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z',
  coffee: 'M4 4h13v11a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5V4Zm13 1h2a3 3 0 1 1 0 6h-2M2 23h18',
  music: 'M9 18V5l12-3v13M9 7l12-3M9 18c0 2-2 3-4 3s-3-1-3-2 2-3 4-3 3 1 3 2Zm12-3c0 2-2 3-4 3s-3-1-3-2 2-3 4-3 3 1 3 2Z',
  mountain: 'm2 21 7-16 4 8 3-6 6 14H2Zm4-8 3 2 3-2',
} as const

export type IconName = keyof typeof paths | keyof typeof badooIcons

export function Icon({ name, size = 24, filled = false, className = '', style }: { name: IconName; size?: number; filled?: boolean; className?: string; style?: CSSProperties }) {
  if (name in badooIcons) {
    const icon = badooIcons[name as keyof typeof badooIcons]
    return <svg width={size} height={size} viewBox={icon.viewBox} fill="none" aria-hidden="true" className={`badoo-icon ${className}`} style={style}>{icon.shape}</svg>
  }
  return <svg width={size} height={size} viewBox="0 0 24 24" fill={filled ? 'currentColor' : 'none'} stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" className={className} style={style}><path d={paths[name as keyof typeof paths]} /></svg>
}
