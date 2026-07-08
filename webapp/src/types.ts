export interface Category {
  id: number
  name: string
  slug: string
  sort_order: number
  active: number
  product_count: number
}

export interface Product {
  id: number
  category_id: number
  brand: string
  name: string
  flavor: string | null
  nicotine: string | null
  puffs_or_pods: string | null
  price: number
  old_price: number | null
  photo_id: string | null
  badge: 'HIT' | 'NEW' | 'SALE' | null
  stock: number
  active: number
}

export interface Promotion {
  id: number
  title: string
  description: string | null
  icon: string
  active: number
}

export interface CartItem {
  product: Product
  quantity: number
}

export interface Order {
  id: number
  tg_id: number
  status: string
  phone: string
  address: string
  total: number
  created_at: string
  items: OrderItem[]
}

export interface OrderItem {
  product_name: string
  quantity: number
  price: number
}
