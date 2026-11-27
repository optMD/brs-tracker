<script setup lang="ts">
// Дата и время одной строкой, как DateField. Значение вида 2026-11-20T18:30
import { Bell, X } from 'lucide-vue-next'
import { computed } from 'vue'
import { fmtRel } from '@/lib/dates'

const model = defineModel<string | null>({ required: true })
defineProps<{ label: string; hint?: string }>()
const text = computed(() => (model.value ? `${fmtRel(model.value.slice(0, 10))}, ${model.value.slice(11, 16)}` : 'Не задано'))
const update = (e: Event) => { model.value = (e.target as HTMLInputElement).value || null }
const show = (e: Event) => (e.target as HTMLInputElement).showPicker?.()
</script>

<template>
  <div class="row tap">
    <div class="txt"><span class="lb">{{ label }}</span><small v-if="hint">{{ hint }}</small></div>
    <div class="ctl">
      <span class="val" :class="{ empty: !model }"><Bell :size="16" /><span>{{ text }}</span></span>
      <button v-if="model" type="button" class="clr" aria-label="Очистить" @click.stop="model = null"><X :size="18" /></button>
    </div>
    <input type="datetime-local" class="date-input" :value="model ?? ''" @input="update" @click="show">
  </div>
</template>
