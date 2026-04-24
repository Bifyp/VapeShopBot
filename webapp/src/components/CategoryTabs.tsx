import { Category } from '../types'

export function CategoryTabs({
  categories,
  active,
  onSelect,
}: {
  categories: Category[]
  active: number | null
  onSelect: (id: number | null) => void
}) {
  return (
    <div className="flex gap-2 overflow-x-auto px-4 mb-5 pb-1 scrollbar-hide">
      <button
        onClick={() => onSelect(null)}
        className={`shrink-0 px-4 py-1.5 rounded-full text-sm font-medium transition ${
          active === null ? 'bg-white text-black' : 'bg-dark-card text-gray-400 border border-dark-border'
        }`}
      >
        Все товары
      </button>
      {categories.map(cat => (
        <button
          key={cat.id}
          onClick={() => onSelect(cat.id)}
          className={`shrink-0 px-4 py-1.5 rounded-full text-sm font-medium transition ${
            active === cat.id ? 'bg-white text-black' : 'bg-dark-card text-gray-400 border border-dark-border'
          }`}
        >
          {cat.name}
        </button>
      ))}
    </div>
  )
}
