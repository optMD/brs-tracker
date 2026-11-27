<script setup lang="ts">
import { BellRing } from 'lucide-vue-next'
import { onMounted, reactive, ref, watch } from 'vue'
import { api } from '@/api'
import BottomSheet from '@/components/ui/BottomSheet.vue'
import FormGroup from '@/components/ui/FormGroup.vue'
import NumberField from '@/components/ui/NumberField.vue'
import TimeField from '@/components/ui/TimeField.vue'
import ToggleRow from '@/components/ui/ToggleRow.vue'
import { disablePush, enablePush, hasSubscription, needsInstall, pushSupported, timezone } from '@/lib/push'
import { useUi } from '@/stores/ui'
import type { NotifPrefs } from '@/types'

const ui = useUi()
const prefs = reactive<NotifPrefs>({ enabled: false, digest_time: '09:00', tz: timezone(), weekends: true, skip_secured: true, big_lead: 5, evening: true, evening_time: '20:00', devices: 0 })
const loaded = ref(false)
const on = ref(false) // это устройство подписано
const busy = ref(false)
const status = ref('')
const supported = pushSupported() && window.isSecureContext
const needInstall = needsInstall()
const denied = supported && Notification.permission === 'denied'

onMounted(async () => {
  Object.assign(prefs, await api<NotifPrefs>('GET', '/api/notify/prefs'))
  on.value = prefs.enabled && (await hasSubscription())
  loaded.value = true
})

async function save() {
  const { devices: _d, ...body } = prefs
  Object.assign(prefs, await api<NotifPrefs>('PUT', '/api/notify/prefs', { ...body, tz: timezone() }))
}
// настройки сохраняются сами, чуть погодя после последнего изменения
let timer = 0
watch(() => [prefs.digest_time, prefs.weekends, prefs.skip_secured, prefs.big_lead, prefs.evening, prefs.evening_time], () => {
  if (!loaded.value) return
  clearTimeout(timer)
  timer = window.setTimeout(() => save().catch(() => {}), 500)
})
const setLead = (v: number | null) => { prefs.big_lead = Math.min(30, Math.max(2, Math.round(v ?? 5))) }

async function setOn(v: boolean) {
  on.value = v
  busy.value = true
  status.value = ''
  try {
    if (v) {
      await enablePush()
      prefs.enabled = true
      await save()
    } else {
      await disablePush()
      const cur = await api<NotifPrefs>('GET', '/api/notify/prefs')
      prefs.devices = cur.devices
      if (cur.devices === 0) { prefs.enabled = false; await save() }
    }
  } catch (e) {
    on.value = !v
    ui.toast(e instanceof Error ? e.message : 'Не получилось')
  } finally { busy.value = false }
}
async function test() {
  status.value = ''
  try { await api('POST', '/api/push/test'); status.value = 'Отправлено. Загляни в шторку уведомлений.' } catch { /* текст ошибки покажет toast */ }
}
</script>

<template>
  <BottomSheet title="Уведомления" @close="ui.close()">
    <template #right><button class="tx" @click="ui.close()">Готово</button></template>
    <p v-if="!supported" class="note bad">Здесь уведомления недоступны. Нужен https и браузер с поддержкой push.</p>
    <p v-else-if="needInstall" class="note">На iPhone уведомления работают только у приложения на главном экране. Сначала поставь сайт («Поделиться», затем «На экран Домой»), потом включи их.</p>
    <p v-else-if="denied" class="note bad">Для сайта запрещены уведомления. Разреши их в настройках сайта в браузере.</p>

    <FormGroup title="Это устройство">
      <label class="row tap" :class="{ off: !supported || needInstall || denied || busy }">
        <div class="txt"><span class="lb">Присылать уведомления</span><small>{{ on ? 'включены' : 'выключены' }}</small></div>
        <input type="checkbox" class="switch" :checked="on" :disabled="!supported || needInstall || denied || busy" @change="setOn(($event.target as HTMLInputElement).checked)">
      </label>
    </FormGroup>

    <FormGroup title="Утренняя сводка" hint="Одно уведомление в день: что сдать сегодня и завтра и какие большие работы пора начинать. Если сказать нечего, ничего не придёт.">
      <TimeField v-model="prefs.digest_time" label="Время" />
      <ToggleRow v-model="prefs.weekends" label="В выходные" />
      <ToggleRow v-model="prefs.skip_secured" label="Молчать про закрытые дисциплины" hint="где цель уже обеспечена" />
    </FormGroup>

    <FormGroup title="Вечернее напоминание" hint="Вечером накануне: что сдавать завтра и какая большая работа уже на носу. Если сказать нечего, ничего не придёт.">
      <ToggleRow v-model="prefs.evening" label="Присылать вечером" />
      <TimeField v-if="prefs.evening" v-model="prefs.evening_time" label="Время" />
    </FormGroup>

    <FormGroup title="Большие работы" hint="Большие работы (подготовка «Большое» или «Авто», если работа большая) попадают в утреннюю сводку каждый день, пока идёт подготовка. Просроченное напоминает неделю. Для «На паре» только накануне и в день срока.">
      <NumberField :model-value="prefs.big_lead" label="Начинать за" suffix="дн." @update:model-value="setLead" />
    </FormGroup>

    <p class="note muted">Личное напоминание на точное время ставится в самой задаче.</p>
    <button class="btn block test" :disabled="!on" @click="test"><BellRing :size="18" />Отправить проверочное</button>
    <p v-if="status" class="note muted">{{ status }}</p>
  </BottomSheet>
</template>

<style scoped>
.note { margin: 1rem .3rem 0; font-size: .85rem; }
.note.bad { color: var(--danger); }
.off { opacity: .5; }
.test { margin-top: 1.2rem; }
.test:disabled { opacity: .4; }
</style>
