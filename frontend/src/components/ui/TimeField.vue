<script setup lang="ts">
import { Clock } from 'lucide-vue-next'

const model = defineModel<string>({ required: true })
defineProps<{ label: string; hint?: string }>()
const update = (e: Event) => { const v = (e.target as HTMLInputElement).value; if (v) model.value = v }
const show = (e: Event) => (e.target as HTMLInputElement).showPicker?.()
</script>

<template>
  <div class="row tap">
    <div class="txt"><span class="lb">{{ label }}</span><small v-if="hint">{{ hint }}</small></div>
    <div class="ctl"><span class="val"><Clock :size="16" /><span>{{ model }}</span></span></div>
    <input type="time" class="date-input" :value="model" @input="update" @click="show">
  </div>
</template>
