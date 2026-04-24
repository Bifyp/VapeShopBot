export function StatsBar() {
  return (
    <div className="flex items-center justify-around mx-4 mb-5 py-3 bg-dark-card rounded-2xl border border-dark-border">
      <div className="text-center">
        <p className="text-xl font-bold text-white">200+</p>
        <p className="text-[10px] text-gray-500 uppercase tracking-wider">Товаров</p>
      </div>
      <div className="w-px h-8 bg-dark-border" />
      <div className="text-center">
        <p className="text-xl font-bold text-white">24ч</p>
        <p className="text-[10px] text-gray-500 uppercase tracking-wider">Доставка</p>
      </div>
      <div className="w-px h-8 bg-dark-border" />
      <div className="text-center">
        <p className="text-xl font-bold text-white">PL</p>
        <p className="text-[10px] text-gray-500 uppercase tracking-wider">Польша</p>
      </div>
    </div>
  )
}
