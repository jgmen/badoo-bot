type Layout = 'profile' | 'grid' | 'list' | 'card' | 'messages'

/** Placeholders seguem o estado de carregamento fornecido pela tela. */
export function LoadingState({ label, layout }: { label: string; layout?: Layout }) {
  return <div className={`loading-state ${layout ? `loading-state-${layout}` : 'loading-state-inline'}`} role="status">
    <div className="real-loading"><span className="real-spinner" aria-hidden="true" />{label}</div>
    {layout && <div className="loading-placeholders" aria-hidden="true">
      {Array.from({ length: layout === 'grid' || layout === 'list' || layout === 'messages' ? 4 : 1 }, (_, index) =>
        <div className="loading-placeholder" key={index}>
          <span className="skeleton skeleton-image" />
          <div className="skeleton-copy"><span className="skeleton skeleton-title" /><span className="skeleton skeleton-line" /><span className="skeleton skeleton-line short" /></div>
        </div>)}
    </div>}
  </div>
}
