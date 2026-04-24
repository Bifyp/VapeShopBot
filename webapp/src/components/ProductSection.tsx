import { Product } from '../types'
import { ProductCard } from './ProductCard'

export function ProductSection({
  title,
  count,
  products,
  onAdd,
  onViewAll,
}: {
  title: string
  count: number
  products: Product[]
  onAdd: (p: Product) => void
  onViewAll: () => void
}) {
  return (
    <section className="mb-6">
      <div className="flex items-center justify-between px-4 mb-3">
        <h2 className="text-xl font-bold text-white">{title}</h2>
        <button onClick={onViewAll} className="text-sm text-gray-400 hover:text-white transition">
          Все {count} →
        </button>
      </div>
      <div className="flex gap-3 overflow-x-auto px-4 pb-2 scrollbar-hide">
        {products.map(p => (
          <ProductCard key={p.id} product={p} onAdd={onAdd} />
        ))}
      </div>
    </section>
  )
}
