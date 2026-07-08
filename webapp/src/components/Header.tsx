export function Header({
  cartCount,
  onCartClick,
  onSearchClick,
  onSupportClick,
}: {
  cartCount: number
  onCartClick: () => void
  onSearchClick: () => void
  onSupportClick: () => void
}) {
  return (
    <header className="sticky top-0 z-50 bg-dark-bg/90 backdrop-blur-md px-4 py-3 flex items-center justify-between border-b border-dark-border">
      <h1 className="text-xl font-black text-white tracking-wider italic">
        MMM<span className="text-gray-500 text-sm font-normal">.PL</span>
      </h1>
      <div className="flex items-center gap-3">
        <button onClick={onSupportClick} className="text-gray-400 hover:text-white transition">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
          </svg>
        </button>
        <button onClick={onSearchClick} className="text-gray-400 hover:text-white transition">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <circle cx="11" cy="11" r="8" />
            <path d="m21 21-4.3-4.3" />
          </svg>
        </button>
        <button onClick={onCartClick} className="relative text-gray-400 hover:text-white transition">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z" />
            <path d="M3 6h18" />
            <path d="M16 10a4 4 0 0 1-8 0" />
          </svg>
          {cartCount > 0 && (
            <span className="absolute -top-1 -right-1 bg-white text-black text-[10px] font-bold w-4 h-4 rounded-full flex items-center justify-center">
              {cartCount}
            </span>
          )}
        </button>
      </div>
    </header>
  )
}
