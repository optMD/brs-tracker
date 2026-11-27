import { defineStore } from 'pinia'
import { ref } from 'vue'
import { api } from '@/api'
import { LATEST } from '@/changelog'
import type { User } from '@/types'

export const useAuth = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const checked = ref(false)

  async function check() {
    try { user.value = await api('GET', '/api/auth/me') } catch { user.value = null } finally { checked.value = true }
  }
  const login = async (login: string, password: string) => { user.value = await api('POST', '/api/auth/login', { login, password }) }
  async function register(login: string, password: string, code: string) {
    user.value = await api('POST', '/api/auth/register', { login, password, code })
    await markSeen() // новичку «что нового» не нужно
  }
  async function logout() { await api('POST', '/api/auth/logout'); user.value = null }
  /** Запоминаем на сервере, что человек видел последнюю версию, поэтому окно не вылезет на другом устройстве. */
  async function markSeen() {
    if (!user.value || user.value.seen_version === LATEST) return
    user.value.seen_version = LATEST
    await api('POST', '/api/auth/seen', { version: LATEST }).catch(() => {})
  }
  const changePassword = (old: string, pw: string) => api('POST', '/api/auth/password', { old, new: pw })
  return { user, checked, check, login, register, logout, markSeen, changePassword }
})
