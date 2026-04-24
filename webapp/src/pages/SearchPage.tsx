import { useState } from 'react'
import { api } from '../api/client'
import { Product } from '../types'
import { ProductCard } from '../components/ProductCard'

export function SearchPage({
  onAdd,
  onClose,
}: {
  onAdd: (p: Product) => void
  onClose: () => void
}) {
  const [query, setQuery] = useState('')
  const [results, setResults] = useState<Product[]>([])
  const [searched, setSearched] = useState(false)

  const handleSearch = async () => {
    if (query.trim().length < 2) return
    try {
      const data = await api.searchProducts(query.trim())
      setResults(data)
      setSearched(true)
    } catch (e) {
      console.error(e)
    }
  }

  return (
    <div className="p-4">
      <div className="flex items-center gap-2 mb-4">
        <button onClick={onClose} className="text-gray-400">←</button>
        <input
          type="text"
          placeholder="Поиск товаров..."
          value={query}
          onChange={e => setQuery(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && handleSearch()}
          autoFocus
          className="flex-1 bg-dark-card rounded-full px-4 py-2 text-white text-sm outline-none border border-dark-border focus:border-white/30"
        />
        <button onClick={handleSearch} className="text-white text-sm font-medium">Найти</button>
      </div>

      {searched && results.length === 0 && (
        <p className="text-gray-500 text-center py-12">Ничего не найдено</p>
      )}

      <div className="grid grid-cols-2 gap-3">
        {results.map(p => (
          <div key={p.id} className="w-full">
            <ProductCard product={p} onAdd={onAdd} />
          </div>
        ))}
      </div>
    </div>
  )
}
