import { Category, Product, Promotion, Order } from '../types'

const BASE = '/api'

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const tg = (window as any).Telegram?.WebApp
  const headers: Record<string, string> = { 'Content-Type': 'application/json' }
  if (tg?.initData) {
    headers['X-Telegram-Init-Data'] = tg.initData
  }
  const res = await fetch(`${BASE}${path}`, { ...init, headers: { ...headers, ...init?.headers } })
  if (!res.ok) throw new Error(`${res.status}`)
  return res.json()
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
  createOrder: (items: { product_id: number; name: string; price: number; quantity: number }[], phone: string, address: string) =>
    request<{ order_id: number; status: string }>('/orders/create', {
      method: 'POST',
      body: JSON.stringify({ items, phone, address }),
    }),
  getMyOrders: () => request<Order[]>('/orders/my'),
  getMe: () => request<any>('/user/me'),
}
