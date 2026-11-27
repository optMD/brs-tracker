<script setup lang="ts">
import { Calendar, X } from 'lucide-vue-next'
import { fmtRel } from '@/lib/dates'

const model = defineModel<string | null>({ required: true })
defineProps<{ label: string; hint?: string }>()
const update = (e: Event) => { model.value = (e.target as HTMLInputElement).value || null }
const show = (e: Event) => (e.target as HTMLInputElement).showPicker?.()
</script>

<template>
  <div class="row tap">
    <div class="txt"><span class="lb">{{ label }}</span><small v-if="hint">{{ hint }}</small></div>
    <div class="ctl">
      <span class="val" :class="{ empty: !model }"><Calendar :size="16" /><span>{{ model ? fmtRel(model) : 'Не задано' }}</span></span>
      <button v-if="model" type="button" class="clr" aria-label="Очистить" @click.stop="model = null"><X :size="18" /></button>
    </div>
    <input type="date" class="date-input" :value="model ?? ''" @input="update" @click="show">
  </div>
</template>
