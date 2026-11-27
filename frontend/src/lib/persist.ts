import { reactive, watch } from 'vue'

/** Объект настроек, который сам сохраняется в localStorage. */
export function persisted<T extends object>(key: string, defaults: T): T {
  let saved = {}
  try { saved = JSON.parse(localStorage.getItem(key) || '{}') } catch { /* битые данные */ }
  const s = reactive({ ...defaults, ...saved }) as T
  watch(s, () => { try { localStorage.setItem(key, JSON.stringify(s)) } catch { /* хранилище недоступно */ } }, { deep: true })
  return s
}
