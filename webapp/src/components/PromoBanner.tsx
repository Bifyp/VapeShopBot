import { Promotion } from '../types'

export function PromoBanner({ promo }: { promo: Promotion }) {
  return (
    <div className="flex items-center gap-3 mx-4 mb-2 p-4 bg-dark-card rounded-2xl border border-dark-border">
      <span className="text-2xl">{promo.icon}</span>
      <div className="flex-1 min-w-0">
        <p className="text-sm font-semibold text-white">{promo.title}</p>
        {promo.description && <p className="text-xs text-gray-400 truncate">{promo.description}</p>}
      </div>
      <span className="text-gray-500">›</span>
    </div>
  )
}
