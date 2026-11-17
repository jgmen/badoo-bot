import { Icon, type IconName } from './Icon'

export function FilterRow({ title, value, description, icon, onClick }: { title: string; value?: string; description?: string; icon?: IconName; onClick: () => void }) {
  return <button className="filter-row" type="button" onClick={onClick}>
    {icon && <Icon name={icon} size={24} />}
    <span className="filter-row-copy"><span>{title}</span>{description && <small>{description}</small>}</span>
    {value && <span className="filter-row-value">{value}</span>}<Icon name="chevron" size={16} />
  </button>
}
