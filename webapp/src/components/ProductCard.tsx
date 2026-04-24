import { Product } from '../types'

const BADGE_STYLES: Record<string, string> = {
  HIT: 'bg-red-500',
  NEW: 'bg-yellow-500 text-black',
  SALE: 'bg-green-500',
}

export function ProductCard({
  product,
  onAdd,
}: {
  product: Product
  onAdd: (p: Product) => void
}) {
  const discount = product.old_price
    ? Math.round(((product.old_price - product.price) / product.old_price) * 100)
    : null

  return (
    <div className="bg-dark-card rounded-2xl p-3 flex flex-col min-w-[150px] w-[150px] shrink-0 relative">
      {product.badge && (
        <span
          className={`absolute top-2 left-2 text-[10px] font-bold px-2 py-0.5 rounded-full text-white ${BADGE_STYLES[product.badge] ?? 'bg-gray-600'}`}
        >
          {product.badge === 'SALE' && discount ? `-${discount}%` : product.badge === 'HIT' ? 'ХИТ' : product.badge}
        </span>
      )}

      <div className="h-28 flex items-center justify-center mb-2">
        {product.photo_id ? (
          <img src={`/api/photos/${product.photo_id}`} alt={product.name} className="max-h-full object-contain" />
        ) : (
          <div className="w-16 h-24 bg-dark-border rounded-lg" />
        )}
      </div>

      <p className="text-[10px] text-gray-500 uppercase tracking-wider">{product.brand}</p>
      <p className="text-sm font-semibold text-white leading-tight">{product.name}</p>
      {(product.flavor || product.nicotine) && (
        <p className="text-[11px] text-gray-400 mt-0.5">
          {[product.flavor, product.nicotine].filter(Boolean).join(' · ')}
        </p>
      )}

      <div className="mt-auto pt-2 flex items-center justify-between">
        <div>
          <span className="text-white font-bold text-sm">{product.price} zł</span>
          {product.old_price && (
            <span className="text-gray-500 text-[11px] line-through ml-1">{product.old_price}</span>
          )}
        </div>
        <button
          onClick={() => onAdd(product)}
          className="w-7 h-7 rounded-full bg-white/10 flex items-center justify-center text-white text-lg hover:bg-white/20 transition"
        >
          +
        </button>
      </div>
    </div>
  )
}
