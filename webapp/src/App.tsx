import { useState, useEffect } from 'react'
import { Header } from './components/Header'
import { HomePage } from './pages/HomePage'
import { CartPage } from './pages/CartPage'
import { SearchPage } from './pages/SearchPage'
import { useCart } from './hooks/useCart'
import { useTelegram } from './hooks/useTelegram'
import { Product } from './types'

type Page = 'home' | 'cart' | 'search'

export default function App() {
  const [page, setPage] = useState<Page>('home')
  const [activeCategory, setActiveCategory] = useState<number | null>(null)
  const { items, addToCart, removeFromCart, updateQuantity, clearCart, total, count } = useCart()
  const { ready, haptic, expand } = useTelegram()

  useEffect(() => {
    ready()
    expand()
  }, [ready, expand])

  const handleAdd = (product: Product) => {
    haptic('medium')
    addToCart(product)
  }

  const handleViewCategory = (id: number) => {
    setActiveCategory(id)
    setPage('home')
  }

  return (
    <div className="min-h-screen bg-dark-bg text-white">
      <Header cartCount={count} onCartClick={() => setPage('cart')} onSearchClick={() => setPage('search')} onSupportClick={() => {}} />

      {page === 'home' && <HomePage onAdd={handleAdd} onViewCategory={handleViewCategory} />}
      {page === 'cart' && (
        <CartPage
          items={items}
          total={total}
          onUpdateQty={updateQuantity}
          onRemove={removeFromCart}
          onClear={clearCart}
          onClose={() => setPage('home')}
        />
      )}
      {page === 'search' && <SearchPage onAdd={handleAdd} onClose={() => setPage('home')} />}
    </div>
  )
}
