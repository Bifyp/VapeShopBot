import { useEffect, useState } from 'react'
import { api } from '../api/client'
import { Category, Product, Promotion } from '../types'
import { HeroBanner } from '../components/HeroBanner'
import { StatsBar } from '../components/StatsBar'
import { CategoryTabs } from '../components/CategoryTabs'
import { PromoBanner } from '../components/PromoBanner'
import { ProductSection } from '../components/ProductSection'
import { ProductCard } from '../components/ProductCard'

export function HomePage({
  onAdd,
  onViewCategory,
}: {
  onAdd: (p: Product) => void
  onViewCategory: (id: number) => void
}) {
  const [categories, setCategories] = useState<Category[]>([])
  const [productsByCategory, setProductsByCategory] = useState<Record<number, Product[]>>({})
  const [promos, setPromos] = useState<Promotion[]>([])
  const [activeTab, setActiveTab] = useState<number | null>(null)
  const [allProducts, setAllProducts] = useState<Product[]>([])
  const [loading, setLoading] = useState(true)
  const [workingHours, setWorkingHours] = useState<string>('')

  const handleFAQ = () => {
    alert(`Часто задаваемые вопросы:

• Как оформить заказ?
  Добавьте товары в корзину, укажите телефон и адрес доставки.

• Сколько стоит доставка?
  Бесплатная доставка от 200 zł. Иначе стоимость уточняйте у менеджера.

• Время работы: ${workingHours}

• Минимальная сумма заказа: 50 zł

• Как связаться с поддержкой?
  Нажмите на иконку чата в шапке приложения.`)
  }

  useEffect(() => {
    let mounted = true
    async function load() {
      try {
        const [cats, prms, all, settings] = await Promise.all([
          api.getCategories(),
          api.getPromos(),
          api.getProducts({ limit: 200 }),
          api.getSettings(),
        ])
        if (!mounted) return
        setCategories(cats)
        setPromos(prms)
        setAllProducts(all)
        setWorkingHours(settings.working_hours)

        const byCategory: Record<number, Product[]> = {}
        for (const cat of cats) {
          byCategory[cat.id] = all.filter(p => p.category_id === cat.id)
        }
        setProductsByCategory(byCategory)
      } catch (e) {
        console.error(e)
      } finally {
        if (mounted) setLoading(false)
      }
    }
    load()
    return () => { mounted = false }
  }, [])

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="w-8 h-8 border-2 border-white/20 border-t-white rounded-full animate-spin" />
      </div>
    )
  }

  const filtered = activeTab ? allProducts.filter(p => p.category_id === activeTab) : null

  return (
    <div className="pb-20">
      <HeroBanner workingHours={workingHours} onFAQ={handleFAQ} />
      <StatsBar />
      <CategoryTabs categories={categories} active={activeTab} onSelect={setActiveTab} />

      {promos.map(p => (
        <PromoBanner key={p.id} promo={p} />
      ))}
      {promos.length > 0 && <div className="mb-4" />}

      {filtered ? (
        <div className="px-4 grid grid-cols-2 gap-3">
          {filtered.map(p => (
            <div key={p.id} className="w-full">
              <ProductCard product={p} onAdd={onAdd} />
            </div>
          ))}
          {filtered.length === 0 && <p className="text-gray-500 col-span-2 text-center py-8">Товаров нет</p>}
        </div>
      ) : (
        categories.map(cat => {
          const prods = productsByCategory[cat.id] ?? []
          if (prods.length === 0) return null
          return (
            <ProductSection
              key={cat.id}
              title={cat.name}
              count={cat.product_count}
              products={prods.slice(0, 8)}
              onAdd={onAdd}
              onViewAll={() => onViewCategory(cat.id)}
            />
          )
        })
      )}
    </div>
  )
}
