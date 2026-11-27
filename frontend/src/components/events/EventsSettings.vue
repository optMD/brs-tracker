<script setup lang="ts">
import BottomSheet from '@/components/ui/BottomSheet.vue'
import FormGroup from '@/components/ui/FormGroup.vue'
import Segmented from '@/components/ui/Segmented.vue'
import ToggleRow from '@/components/ui/ToggleRow.vue'
import { evPrefs as prefs } from '@/stores/evPrefs'
import { useUi } from '@/stores/ui'

const ui = useUi()
const groups = [{ value: 'time', label: 'По срокам' }, { value: 'subject', label: 'По дисциплинам' }]
</script>

<template>
  <BottomSheet title="Настройки событий" @close="ui.close()">
    <template #right><button class="tx" @click="ui.close()">Готово</button></template>
    <FormGroup title="Группировка" hint="По срокам: просрочено, сегодня, завтра и дальше. По дисциплинам: свёрнутые строки с ближайшим сроком.">
      <Segmented :model-value="prefs.group" :options="groups" @update:model-value="prefs.group = $event as 'time' | 'subject'" />
    </FormGroup>
    <FormGroup title="Что показывать">
      <ToggleRow v-model="prefs.showDone" label="Сданные и выполненные" />
      <ToggleRow v-model="prefs.flags" label="Мои дедлайны" hint="флажок рядом с датой" />
    </FormGroup>
  </BottomSheet>
</template>
