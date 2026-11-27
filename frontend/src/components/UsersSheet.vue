<script setup lang="ts">
// Только для администратора: выдать временный пароль тому, кто забыл свой
import { Copy, KeyRound } from 'lucide-vue-next'
import { onMounted, ref } from 'vue'
import { api } from '@/api'
import BottomSheet from '@/components/ui/BottomSheet.vue'
import FormGroup from '@/components/ui/FormGroup.vue'
import { useUi } from '@/stores/ui'

const ui = useUi()
const users = ref<{ id: number; login: string }[]>([])
const issued = ref<{ login: string; password: string } | null>(null)

onMounted(async () => { users.value = await api('GET', '/api/admin/users') })
async function reset(u: { id: number; login: string }) {
  if (!confirm(`Выдать временный пароль для ${u.login}? Старый перестанет работать.`)) return
  issued.value = await api('POST', `/api/admin/users/${u.id}/reset`)
}
const copy = () => navigator.clipboard?.writeText(issued.value!.password).then(() => ui.toast('Скопировано'))
</script>

<template>
  <BottomSheet title="Пользователи" @close="ui.close()">
    <template #right><button class="tx" @click="ui.close()">Готово</button></template>
    <div v-if="issued" class="issued">
      <small>Временный пароль для {{ issued.login }}</small>
      <b>{{ issued.password }}</b>
      <button class="btn block" @click="copy"><Copy :size="16" />Скопировать</button>
      <small>Отправь его человеку. Он войдёт и сменит пароль в Настройках.</small>
    </div>
    <FormGroup :title="`Всего: ${users.length}`">
      <button v-for="u in users" :key="u.id" class="row tap" style="width: 100%" @click="reset(u)">
        <KeyRound :size="18" class="muted" /><span class="lb">{{ u.login }}</span><small style="margin-left: auto">выдать пароль</small>
      </button>
    </FormGroup>
  </BottomSheet>
</template>

<style scoped>
.issued { margin-top: 1rem; padding: 1rem; background: var(--surface); border: 1px solid var(--primary); border-radius: 1rem; display: flex; flex-direction: column; gap: .5rem; text-align: center; }
.issued b { font-size: 1.8rem; letter-spacing: .08em; user-select: text; -webkit-user-select: text; }
</style>
