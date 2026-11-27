<script setup lang="ts">
// Строка-выбор: по тапу открывается шторка со списком (с поиском, если вариантов много)
import { ChevronRight } from 'lucide-vue-next'
import { computed } from 'vue'
import { useUi } from '@/stores/ui'
import type { Opt } from '@/types'

const model = defineModel<string | number | null>({ required: true })
const p = defineProps<{ label: string; hint?: string; options: Opt[]; title?: string }>()
const ui = useUi()
const current = computed(() => p.options.find((o) => o.value === model.value))

function pick() {
  ui.open('picker', {
    title: p.title ?? p.label, options: p.options, value: model.value,
    pick: (v: string | number | null) => { model.value = v; ui.close() },
  })
}
</script>

<template>
  <div class="row tap" @click="pick">
    <div class="txt"><span class="lb">{{ label }}</span><small v-if="hint">{{ hint }}</small></div>
    <div class="ctl">
      <span class="val" :class="{ empty: model === null }"><span>{{ current?.label ?? 'Не выбрано' }}</span></span>
      <ChevronRight :size="18" class="muted" />
    </div>
  </div>
</template>
