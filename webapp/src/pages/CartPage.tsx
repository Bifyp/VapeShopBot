import { useState, useEffect } from 'react'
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
  const [promoCode, setPromoCode] = useState('')
  const [promoDiscount, setPromoDiscount] = useState(0)
  const [promoMessage, setPromoMessage] = useState('')
  const [checkingPromo, setCheckingPromo] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [success, setSuccess] = useState(false)
  const [error, setError] = useState('')
  const [createdOrderId, setCreatedOrderId] = useState<number | null>(null)
  const [minFreeDelivery, setMinFreeDelivery] = useState(200)
  const [currency, setCurrency] = useState('zł')
  const [minOrderAmount, setMinOrderAmount] = useState(50)

  useEffect(() => {
    // Загружаем настройки магазина
    api.getSettings().then(settings => {
      setMinFreeDelivery(parseFloat(settings.min_free_delivery))
      setCurrency(settings.currency)
      setMinOrderAmount(parseFloat(settings.min_order_amount))
    }).catch(() => {
      // Используем значения по умолчанию
    })
  }, [])

  const finalTotal = total - promoDiscount

  const needForFreeDelivery = minFreeDelivery - total
  const hasFreeDelivery = total >= minFreeDelivery

  const handleCheckPromo = async () => {
    if (!promoCode.trim()) return
    setCheckingPromo(true)
    setPromoMessage('')
    try {
      const result = await api.validatePromoCode(promoCode, total)
      if (result.valid) {
        setPromoDiscount(result.discount)
        setPromoMessage(`✅ ${result.message}`)
      } else {
        setPromoDiscount(0)
        setPromoMessage(`❌ ${result.message}`)
      }
    } catch (e) {
      setPromoDiscount(0)
      setPromoMessage('❌ Ошибка проверки промокода')
    } finally {
      setCheckingPromo(false)
    }
  }

  const handleOrder = async () => {
    if (!phone.trim() || !address.trim()) return
    setSubmitting(true)
    setError('')
    try {
      const orderItems = items.map(i => ({
        product_id: i.product.id,
        name: `${i.product.brand} ${i.product.name}`,
        price: i.product.price,
        quantity: i.quantity,
      }))
      const result = await api.createOrder(orderItems, phone, address)
      setCreatedOrderId(result.order_id)
      setSuccess(true)
      onClear()
    } catch (e: any) {
      console.error('Order error:', e)
      const errorMessages: Record<string, string> = {
        ERR_RATE_LIMIT: 'Слишком много заказов. Попробуйте через 20 минут',
        ERR_AUTH: 'Ошибка авторизации. Перезапустите приложение из бота',
        ERR_FORBIDDEN: 'Доступ запрещен',
        ERR_NOT_FOUND: 'Ресурс не найден',
        ERR_BAD_REQUEST: 'Неверные данные заказа. Проверьте наличие товаров.',
        ERR_VALIDATION: 'Проверьте данные: телефон (мин. 8 символов), адрес (мин. 5 символов)',
        ERR_SERVER: 'Ошибка сервера. Попробуйте позже',
        ERR_NETWORK: 'Нет соединения с сервером',
        ERR_UNKNOWN: 'Неизвестная ошибка',
      }
      let errorMsg = errorMessages[e.message] || `Ошибка: ${e.message}`

      // Специальная обработка для ошибок остатков
      if (e.message.includes('закончились') || e.message.includes('Недостаточно')) {
        errorMsg = e.message
      }

      setError(errorMsg)
    } finally {
      setSubmitting(false)
    }
  }

  if (success) {
    return (
      <div className="p-6 text-center">
        <p className="text-4xl mb-4">✅</p>
        <h2 className="text-xl font-bold text-white mb-2">Заказ оформлен!</h2>
        {createdOrderId && <p className="text-white mb-1">Номер заказа: #{createdOrderId}</p>}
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
        {/* Информация о бесплатной доставке */}
        {!hasFreeDelivery && needForFreeDelivery > 0 && (
          <div className="mb-4 p-3 bg-blue-500/20 border border-blue-500/50 rounded-lg text-blue-200 text-sm">
            🚚 Добавьте еще <b>{needForFreeDelivery.toFixed(2)} {currency}</b> для бесплатной доставки!
          </div>
        )}
        {hasFreeDelivery && (
          <div className="mb-4 p-3 bg-green-500/20 border border-green-500/50 rounded-lg text-green-200 text-sm">
            ✅ <b>Бесплатная доставка!</b>
          </div>
        )}

        <div className="flex justify-between text-white font-bold text-lg mb-4">
          <span>Итого:</span>
          <div className="text-right">
            {promoDiscount > 0 && (
              <div className="text-sm text-gray-400 line-through font-normal">{total.toFixed(2)} {currency}</div>
            )}
            <span>{finalTotal.toFixed(2)} {currency}</span>
          </div>
        </div>

        {/* Минимальная сумма заказа */}
        {finalTotal < minOrderAmount && (
          <div className="mb-4 p-3 bg-yellow-500/20 border border-yellow-500/50 rounded-lg text-yellow-200 text-sm">
            ⚠️ Минимальная сумма заказа: <b>{minOrderAmount.toFixed(2)} {currency}</b>
          </div>
        )}

        {/* Промокод */}
        <div className="mb-4">
          <div className="flex gap-2 mb-2">
            <input
              type="text"
              placeholder="Промокод"
              value={promoCode}
              onChange={e => setPromoCode(e.target.value.toUpperCase())}
              className="flex-1 bg-dark-border rounded-lg px-3 py-2 text-white text-sm outline-none focus:ring-1 focus:ring-white/30"
            />
            <button
              onClick={handleCheckPromo}
              disabled={checkingPromo || !promoCode.trim()}
              className="px-4 py-2 bg-white/10 text-white rounded-lg text-sm font-medium disabled:opacity-40 hover:bg-white/20 transition"
            >
              {checkingPromo ? '...' : 'Применить'}
            </button>
          </div>
          {promoMessage && (
            <p className={`text-xs ${promoMessage.startsWith('✅') ? 'text-green-400' : 'text-red-400'}`}>
              {promoMessage}
            </p>
          )}
        </div>

        <input
          type="tel"
          placeholder="Телефон"
          value={phone}
          onChange={e => setPhone(e.target.value)}
          minLength={8}
          className="w-full bg-dark-border rounded-lg px-3 py-2 text-white text-sm mb-2 outline-none focus:ring-1 focus:ring-white/30"
        />
        <input
          type="text"
          placeholder="Адрес доставки"
          value={address}
          onChange={e => setAddress(e.target.value)}
          minLength={5}
          className="w-full bg-dark-border rounded-lg px-3 py-2 text-white text-sm mb-4 outline-none focus:ring-1 focus:ring-white/30"
        />
        {error && (
          <div className="mb-4 p-3 bg-red-500/20 border border-red-500/50 rounded-lg text-red-200 text-sm">
            {error}
          </div>
        )}
        <button
          onClick={handleOrder}
          disabled={submitting || !phone.trim() || !address.trim() || finalTotal < minOrderAmount}
          className="w-full py-3 bg-white text-black rounded-full font-bold text-sm disabled:opacity-40 transition"
        >
          {submitting ? 'Оформляем...' : 'Оформить заказ'}
        </button>
      </div>
    </div>
  )
}
