import { EV_DEFAULTS, type EvPrefs } from '@/lib/events'
import { persisted } from '@/lib/persist'

/** Настройки вкладки «События», хранятся в браузере. */
export const evPrefs = persisted<EvPrefs>('brs.events', EV_DEFAULTS)
