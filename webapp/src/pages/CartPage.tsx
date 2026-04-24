import { useState } from 'react'
import { CartItem } from '../types'
import { api } from '../api/client'

export function CartPage({
  items,
  total,
  onUpdateQty,
  onRemove,
  onClear,
  onClose,
}: {
  items: CartItem[]
  total: number
  onUpdateQty: (id: number, qty: number) => void
  onRemove: (id: number) => void
  onClear: () => void
  onClose: () => void
}) {
  const [phone, setPhone] = useState('')
  const [address, setAddress] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [success, setSuccess] = useState(false)

  const handleOrder = async () => {
    if (!phone.trim() || !address.trim()) return
    setSubmitting(true)
    try {
      const orderItems = items.map(i => ({
        product_id: i.product.id,
        name: `${i.product.brand} ${i.product.name}`,
        price: i.product.price,
        quantity: i.quantity,
      }))
      await api.createOrder(orderItems, phone, address)
      setSuccess(true)
      onClear()
    } catch (e) {
      console.error(e)
    } finally {
      setSubmitting(false)
    }
  }

  if (success) {
    return (
      <div className="p-6 text-center">
        <p className="text-4xl mb-4">✅</p>
        <h2 className="text-xl font-bold text-white mb-2">Заказ оформлен!</h2>
        <p className="text-gray-400 mb-6">Мы свяжемся с вами в ближайшее время</p>
        <button onClick={onClose} className="px-6 py-2 bg-white text-black rounded-full font-medium">
          На главную
        </button>
      </div>
    )
  }

  if (items.length === 0) {
    return (
      <div className="p-6 text-center">
        <p className="text-4xl mb-4">🛒</p>
        <h2 className="text-xl font-bold text-white mb-2">Корзина пуста</h2>
        <p className="text-gray-400 mb-6">Добавьте товары из каталога</p>
        <button onClick={onClose} className="px-6 py-2 bg-white text-black rounded-full font-medium">
          В каталог
        </button>
      </div>
    )
  }

  return (
    <div className="p-4">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-bold text-white">Корзина</h2>
        <button onClick={onClose} className="text-gray-400 text-sm">✕</button>
      </div>

      <div className="space-y-3 mb-6">
        {items.map(item => (
          <div key={item.product.id} className="bg-dark-card rounded-xl p-3 flex items-center gap-3">
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-white truncate">
                {item.product.brand} {item.product.name}
              </p>
              <p className="text-xs text-gray-400">{item.product.price} zł</p>
            </div>
            <div className="flex items-center gap-2">
              <button
                onClick={() => onUpdateQty(item.product.id, item.quantity - 1)}
                className="w-7 h-7 rounded-full bg-dark-border flex items-center justify-center text-white text-sm"
              >
                −
              </button>
              <span className="text-white text-sm w-6 text-center">{item.quantity}</span>
              <button
                onClick={() => onUpdateQty(item.product.id, item.quantity + 1)}
                className="w-7 h-7 rounded-full bg-dark-border flex items-center justify-center text-white text-sm"
              >
                +
              </button>
            </div>
            <button onClick={() => onRemove(item.product.id)} className="text-gray-500 text-xs ml-1">
              🗑
            </button>
          </div>
        ))}
      </div>

      <div className="bg-dark-card rounded-xl p-4 mb-4">
        <div className="flex justify-between text-white font-bold text-lg mb-4">
          <span>Итого:</span>
          <span>{total.toFixed(2)} zł</span>
        </div>
        <input
          type="tel"
          placeholder="Телефон"
          value={phone}
          onChange={e => setPhone(e.target.value)}
          className="w-full bg-dark-border rounded-lg px-3 py-2 text-white text-sm mb-2 outline-none focus:ring-1 focus:ring-white/30"
        />
        <input
          type="text"
          placeholder="Адрес доставки"
          value={address}
          onChange={e => setAddress(e.target.value)}
          className="w-full bg-dark-border rounded-lg px-3 py-2 text-white text-sm mb-4 outline-none focus:ring-1 focus:ring-white/30"
        />
        <button
          onClick={handleOrder}
          disabled={submitting || !phone.trim() || !address.trim()}
          className="w-full py-3 bg-white text-black rounded-full font-bold text-sm disabled:opacity-40 transition"
        >
          {submitting ? 'Оформляем...' : 'Оформить заказ'}
        </button>
      </div>
    </div>
  )
}
