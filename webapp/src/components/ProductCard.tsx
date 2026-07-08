import { useState } from 'react'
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
  const [showDetails, setShowDetails] = useState(false)
  const discount = product.old_price
    ? Math.round(((product.old_price - product.price) / product.old_price) * 100)
    : null

  const stock = product.stock ?? 0
  const isOutOfStock = stock === 0
  const isLowStock = stock > 0 && stock <= 5

  return (
    <div
      className="bg-dark-card rounded-2xl p-3 flex flex-col min-w-[150px] w-[150px] shrink-0 relative cursor-pointer"
      onClick={() => setShowDetails(prev => !prev)}
    >
      {product.badge && (
        <span
          className={`absolute top-2 left-2 text-[10px] font-bold px-2 py-0.5 rounded-full text-white ${BADGE_STYLES[product.badge] ?? 'bg-gray-600'}`}
        >
          {product.badge === 'SALE' && discount ? `-${discount}%` : product.badge === 'HIT' ? 'ХИТ' : product.badge}
        </span>
      )}

      {isOutOfStock && (
        <div className="absolute inset-0 bg-black/60 rounded-2xl flex items-center justify-center z-10">
          <span className="text-white font-bold text-sm">Нет в наличии</span>
        </div>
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

      {isLowStock && !isOutOfStock && (
        <p className="text-[10px] text-orange-400 mt-1">Осталось {stock} шт</p>
      )}

      <div className="mt-auto pt-2 flex items-center justify-between">
        <div>
          <span className="text-white font-bold text-sm">{product.price} zł</span>
          {product.old_price && (
            <span className="text-gray-500 text-[11px] line-through ml-1">{product.old_price}</span>
          )}
        </div>
        <button
          onClick={e => {
            e.stopPropagation()
            if (isOutOfStock) {
              alert('Этого товара сейчас нет в наличии. Хотите добавить его в список желаемого?')
            } else {
              onAdd(product)
            }
          }}
          className={`w-7 h-7 rounded-full flex items-center justify-center text-lg transition ${
            isOutOfStock
              ? 'bg-gray-600 text-gray-400 cursor-not-allowed'
              : 'bg-white/10 text-white hover:bg-white/20'
          }`}
          disabled={isOutOfStock}
        >
          +
        </button>
      </div>

      {showDetails && (
        <div className="mt-2 pt-2 border-t border-white/10 text-[11px] text-gray-300 space-y-1">
          <p><span className="text-white">Вкус:</span> {product.flavor || 'Не указан'}</p>
          {stock > 5 && <p className="text-green-400">В наличии: {stock} шт</p>}
          {isOutOfStock && <p className="text-red-400">Товар закончился. Ожидается поступление.</p>}
          <p className="text-gray-400">Как заказать: нажмите +, перейдите в корзину и оформите заказ.</p>
        </div>
      )}
    </div>
  )
}
