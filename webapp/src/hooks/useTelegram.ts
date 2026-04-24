export function useTelegram() {
  const tg = (window as any).Telegram?.WebApp

  const haptic = (style: 'light' | 'medium' | 'heavy' = 'light') => {
    tg?.HapticFeedback?.impactOccurred(style)
  }

  const close = () => tg?.close()
  const expand = () => tg?.expand()
  const ready = () => tg?.ready()

  const user = tg?.initDataUnsafe?.user as
    | { id: number; first_name: string; last_name?: string; username?: string }
    | undefined

  return { tg, user, haptic, close, expand, ready }
}
