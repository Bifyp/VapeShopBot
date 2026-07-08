import { Category, Product, Promotion, Order } from '../types'

const BASE = '/api'

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const tg = (window as any).Telegram?.WebApp
  const headers: Record<string, string> = { 'Content-Type': 'application/json' }
  if (tg?.initData) {
    headers['X-Telegram-Init-Data'] = tg.initData
  }

  try {
    const res = await fetch(`${BASE}${path}`, { ...init, headers: { ...headers, ...init?.headers } })
    if (!res.ok) {
      let text = ''
      let detail = ''
      try {
        const json = await res.json()
        text = JSON.stringify(json)
        detail = json.detail || ''
      } catch {
        text = await res.text()
      }
      console.error('API Error:', res.status, text)

      if (res.status === 429) throw new Error('ERR_RATE_LIMIT')
      if (res.status === 401) throw new Error('ERR_AUTH')
      if (res.status === 403) throw new Error('ERR_FORBIDDEN')
      if (res.status === 404) throw new Error('ERR_NOT_FOUND')
      if (res.status === 400) {
        // Если есть детальное сообщение об остатках, передаем его
        if (detail && (detail.includes('закончились') || detail.includes('Недостаточно'))) {
          throw new Error(detail)
        }
        throw new Error('ERR_BAD_REQUEST')
      }
      if (res.status === 422) throw new Error('ERR_VALIDATION')
      if (res.status >= 500) throw new Error('ERR_SERVER')

      throw new Error(`ERR_HTTP_${res.status}`)
    }
    return res.json()
  } catch (e: any) {
    if (e.message?.startsWith('ERR_')) throw e
    // Если это сообщение об остатках, пробрасываем его
    if (e.message?.includes('закончились') || e.message?.includes('Недостаточно')) throw e
    throw new Error('ERR_NETWORK')
  }
}

export const api = {
  getCategories: () => request<Category[]>('/catalog/categories'),
  getCategoryProducts: (id: number) => request<Product[]>(`/catalog/categories/${id}/products`),
  getProducts: (params?: { category_id?: number; limit?: number; offset?: number }) => {
    const sp = new URLSearchParams()
    if (params?.category_id) sp.set('category_id', String(params.category_id))
    if (params?.limit) sp.set('limit', String(params.limit))
    if (params?.offset) sp.set('offset', String(params.offset))
    const q = sp.toString()
    return request<Product[]>(`/catalog/products${q ? '?' + q : ''}`)
  },
  getProduct: (id: number) => request<Product>(`/catalog/products/${id}`),
  searchProducts: (q: string) => request<Product[]>(`/catalog/products/search?q=${encodeURIComponent(q)}`),
  getPromos: () => request<Promotion[]>('/promos/'),
  getSettings: () => request<{ shop_name: string; currency: string; delivery_info: string; min_free_delivery: string; min_order_amount: string; working_hours: string }>('/settings/'),
  validatePromoCode: (code: string, orderAmount: number) =>
    request<{ valid: boolean; message: string; discount: number; final_amount: number }>('/promo-codes/validate', {
      method: 'POST',
      body: JSON.stringify({ code, order_amount: orderAmount }),
    }),
  createOrder: (items: { product_id: number; name: string; price: number; quantity: number }[], phone: string, address: string) =>
    request<{ order_id: number; status: string }>('/orders/create', {
      method: 'POST',
      body: JSON.stringify({ items, phone, address }),
    }),
  getMyOrders: () => request<Order[]>('/orders/my'),
  getMe: () => request<any>('/user/me'),
}
