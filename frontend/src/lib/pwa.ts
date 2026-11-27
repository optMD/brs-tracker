import { reactive } from 'vue'
import { persisted } from './persist'

// Установка как приложения. Событие приходит один раз и рано, поэтому слушаем его с самого запуска.
interface InstallEvent extends Event { prompt(): Promise<void>; userChoice: Promise<{ outcome: 'accepted' | 'dismissed' }> }

export const isStandalone = () => matchMedia('(display-mode: standalone)').matches || (navigator as any).standalone === true
export const isIos = /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1)

export const pwa = reactive({ event: null as InstallEvent | null, installed: isStandalone() })
window.addEventListener('beforeinstallprompt', (e) => { e.preventDefault(); pwa.event = e as InstallEvent })
window.addEventListener('appinstalled', () => { pwa.installed = true; pwa.event = null })

export async function install(): Promise<boolean> {
  if (!pwa.event) return false
  await pwa.event.prompt()
  const { outcome } = await pwa.event.userChoice
  pwa.event = null
  return outcome === 'accepted'
}

/** Почему установка может не работать. null, если препятствий не видно. */
export function installProblem(): string | null {
  if (!window.isSecureContext) return 'Сайт открыт без https. Телефон ставит приложение только с https, поэтому включи https на сервере.'
  if (!('serviceWorker' in navigator)) return 'Браузер не поддерживает установку приложений.'
  return null
}

// баннер с предложением: не при первом заходе, а дальше всё реже, если закрывают
const st = persisted('brs.install', { visits: 0, dismissed: 0, until: 0 })
st.visits++
const SNOOZE_DAYS = [3, 14, 60]
export const canOffer = () => !pwa.installed && !installProblem() && st.visits >= 2 && Date.now() > st.until && (!!pwa.event || isIos || /android/i.test(navigator.userAgent))
export function snooze() {
  st.until = Date.now() + SNOOZE_DAYS[Math.min(st.dismissed, SNOOZE_DAYS.length - 1)] * 864e5
  st.dismissed++
}
