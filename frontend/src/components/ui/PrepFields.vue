<script setup lang="ts">
// Как готовиться к работе: от этого зависят напоминания
import { computed } from 'vue'
import FormGroup from './FormGroup.vue'
import NumberField from './NumberField.vue'
import Segmented from './Segmented.vue'
import type { Prep } from '@/types'

const prep = defineModel<Prep>('prep', { required: true })
const lead = defineModel<number | null>('lead', { required: true })
const opts = [{ value: 'auto', label: 'Авто' }, { value: 'normal', label: 'Обычное' }, { value: 'big', label: 'Большое' }, { value: 'class', label: 'На паре' }]
const HINTS: Record<Prep, string> = {
  auto: 'Сам определю по названию и баллам: курсовые, проекты, КР и работы от 20 баллов считаю большими, устные и аудиторные «на паре».',
  normal: 'Напомню накануне и в день срока.',
  big: 'Напомню в начале подготовки, в середине, накануне и в день срока.',
  class: 'Делается только на паре. Напомню накануне и утром в день срока.',
}
const hint = computed(() => HINTS[prep.value])
const setLead = (v: number | null) => { lead.value = v === null ? null : Math.min(60, Math.max(1, Math.round(v))) }
</script>

<template>
  <FormGroup title="Подготовка" :hint="hint">
    <Segmented :model-value="prep" :options="opts" @update:model-value="prep = $event as Prep" />
    <NumberField v-if="prep === 'big'" :model-value="lead" label="Начать за" suffix="дн." hint="пусто: как в настройках уведомлений" @update:model-value="setLead" />
  </FormGroup>
</template>
