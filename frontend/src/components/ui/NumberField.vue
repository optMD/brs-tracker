<script setup lang="ts">
const model = defineModel<number | null>({ required: true })
defineProps<{ label: string; hint?: string; suffix?: string }>()
function update(e: Event) {
  const v = (e.target as HTMLInputElement).value
  model.value = v === '' ? null : Number(v)
}
</script>

<template>
  <label class="row">
    <div class="txt"><span class="lb">{{ label }}</span><small v-if="hint">{{ hint }}</small></div>
    <div class="ctl">
      <input type="number" step="any" inputmode="decimal" placeholder="–" :value="model ?? ''" @input="update">
      <small v-if="suffix">{{ suffix }}</small>
    </div>
  </label>
</template>
