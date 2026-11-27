import { api } from '@/api'
import { isIos, isStandalone } from './pwa'

export const pushSupported = () => 'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window
/** На iPhone уведомления работают только у приложения на экране «Домой». */
export const needsInstall = () => isIos && !isStandalone()
export const timezone = () => Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC'

const toBytes = (b64: string) => {
  const s = atob(b64.replace(/-/g, '+').replace(/_/g, '/').padEnd(Math.ceil(b64.length / 4) * 4, '='))
  return Uint8Array.from(s, (c) => c.charCodeAt(0))
}
const same = (a: ArrayBuffer | null, b: Uint8Array) => !!a && new Uint8Array(a).join() === b.join()

export async function hasSubscription(): Promise<boolean> {
  if (!pushSupported() || Notification.permission !== 'granted') return false
  const reg = await navigator.serviceWorker.ready
  return !!(await reg.pushManager.getSubscription())
}

/** Просит разрешение, подписывает устройство и отдаёт подписку серверу. */
export async function enablePush(): Promise<void> {
  if (await Notification.requestPermission() !== 'granted') throw new Error('Разрешение на уведомления не выдано. Его можно включить в настройках сайта в браузере.')
  const { key } = await api<{ key: string }>('GET', '/api/push/key')
  const reg = await navigator.serviceWorker.ready
  let sub = await reg.pushManager.getSubscription()
  // подписка со старым ключом сервера не работает, пересоздаём
  if (sub && !same(sub.options.applicationServerKey, toBytes(key))) { await sub.unsubscribe(); sub = null }
  sub ??= await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: toBytes(key) })
  const j = sub.toJSON()
  await api('POST', '/api/push/subscribe', { endpoint: j.endpoint, keys: j.keys })
}

export async function disablePush(): Promise<void> {
  const reg = await navigator.serviceWorker.ready
  const sub = await reg.pushManager.getSubscription()
  if (!sub) return
  await api('POST', '/api/push/unsubscribe', { endpoint: sub.endpoint })
  await sub.unsubscribe()
}
