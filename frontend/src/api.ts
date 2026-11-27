export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message)
  }
}

let onUnauthorized = () => {}
let onError = (_msg: string) => {}
export const setApiHandlers = (u: () => void, e: (msg: string) => void) => {
  onUnauthorized = u
  onError = e
}

export async function api<T = unknown>(method: string, url: string, body?: unknown): Promise<T> {
  const r = await fetch(url, {
    method,
    headers: body !== undefined ? { 'Content-Type': 'application/json' } : undefined,
    body: body !== undefined ? JSON.stringify(body) : undefined,
    credentials: 'same-origin',
  })
  if (!r.ok) {
    let msg = 'Ошибка запроса'
    try {
      const j = await r.json()
      msg = typeof j.detail === 'string' ? j.detail : 'Проверь введённые данные'
    } catch { /* тело не json */ }
    if (r.status === 401 && !url.startsWith('/api/auth/')) onUnauthorized()
    else if (!url.endsWith('/me')) onError(msg)
    throw new ApiError(r.status, msg)
  }
  return r.json() as Promise<T>
}
