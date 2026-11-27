<script setup lang="ts">
import { Bell, Check, ChevronRight, Download, KeyRound, LogOut, Sparkles, TriangleAlert, Users } from 'lucide-vue-next'
import { computed } from 'vue'
import BottomSheet from '@/components/ui/BottomSheet.vue'
import FormGroup from '@/components/ui/FormGroup.vue'
import { install, installProblem, isIos, pwa } from '@/lib/pwa'
import { useAuth } from '@/stores/auth'
import { useData } from '@/stores/data'
import { useUi } from '@/stores/ui'

const auth = useAuth()
const data = useData()
const ui = useUi()
// что сказать про установку: ошибка, подсказка для iPhone или для Android
const installHint = computed(() => {
  if (pwa.installed) return ''
  const bad = installProblem()
  if (bad) return bad
  if (pwa.event) return ''
  return isIos ? 'В Safari нажми «Поделиться», затем «На экран Домой».' : 'Открой меню браузера и выбери «Установить приложение» или «Добавить на главный экран».'
})
async function logout() { ui.close(); await auth.logout() }
async function reset() {
  if (!confirm('Удалить все дисциплины, КМ и задачи? Это нельзя отменить.')) return
  await data.resetSemester()
  ui.close()
}
</script>

<template>
  <BottomSheet title="Настройки" @close="ui.close()">
    <template #right><button class="tx" @click="ui.close()">Готово</button></template>
    <FormGroup title="Приложение" :hint="installHint">
      <button class="row tap" style="width: 100%" @click="ui.open('notify')"><Bell :size="18" class="muted" /><span class="lb">Уведомления</span><ChevronRight :size="18" class="muted" style="margin-left: auto" /></button>
      <div v-if="pwa.installed" class="row"><Check :size="18" class="ok" /><span class="lb">Приложение установлено</span></div>
      <button v-else-if="pwa.event" class="row tap" style="width: 100%" @click="install"><Download :size="18" class="muted" /><span class="lb">Установить приложение</span></button>
    </FormGroup>
    <FormGroup :title="`Аккаунт: ${auth.user?.login}`">
      <button class="row tap" style="width: 100%" @click="ui.open('whatsNew')"><Sparkles :size="18" class="muted" /><span class="lb">Что нового</span><ChevronRight :size="18" class="muted" style="margin-left: auto" /></button>
      <button class="row tap" style="width: 100%" @click="ui.open('password')"><KeyRound :size="18" class="muted" /><span class="lb">Сменить пароль</span><ChevronRight :size="18" class="muted" style="margin-left: auto" /></button>
      <button v-if="auth.user?.admin" class="row tap" style="width: 100%" @click="ui.open('users')"><Users :size="18" class="muted" /><span class="lb">Пользователи</span><ChevronRight :size="18" class="muted" style="margin-left: auto" /></button>
      <button class="row tap" style="width: 100%" @click="logout"><LogOut :size="18" class="muted" /><span class="lb">Выйти</span></button>
    </FormGroup>
    <details class="danger-zone">
      <summary><TriangleAlert :size="16" /> Опасная зона</summary>
      <p class="muted">Начало нового семестра: все данные текущего будут удалены.</p>
      <button class="btn danger block" @click="reset">Новый семестр: удалить все данные</button>
    </details>
  </BottomSheet>
</template>

<style scoped>
.danger-zone { margin-top: 1.6rem; padding: .3rem .2rem; }
summary { display: flex; align-items: center; gap: .4rem; color: var(--muted); padding: .6rem .3rem; cursor: pointer; }
p { margin: .4rem .3rem .8rem; font-size: .85rem; }
</style>
