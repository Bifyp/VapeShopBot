export function HeroBanner({ workingHours, onFAQ }: { workingHours?: string; onFAQ?: () => void }) {
  return (
    <div className="relative mx-4 mb-5 rounded-2xl overflow-hidden bg-gradient-to-br from-dark-card to-dark-bg border border-dark-border p-6 pt-8">
      <p className="text-[10px] text-gray-400 tracking-widest uppercase mb-1">— Официальный магазин —</p>
      <h1 className="text-3xl font-black text-white leading-tight">
        ЖИДКОСТИ
        <br />
        <span className="text-gray-400">&</span> КАРТРИДЖИ
      </h1>
      {workingHours && (
        <p className="text-xs text-gray-400 mt-2">🕒 {workingHours}</p>
      )}
      <div className="flex gap-2 mt-4">
        <button className="px-4 py-1.5 bg-white text-black rounded-full text-sm font-medium">В каталог</button>
        <button className="px-4 py-1.5 bg-dark-border text-white rounded-full text-sm font-medium">Акции</button>
        {onFAQ && (
          <button onClick={onFAQ} className="px-4 py-1.5 bg-dark-border text-white rounded-full text-sm font-medium">FAQ</button>
        )}
      </div>
    </div>
  )
}
