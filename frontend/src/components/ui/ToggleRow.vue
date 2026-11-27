<script setup lang="ts">
const model = defineModel<boolean>({ required: true })
defineProps<{ label: string; hint?: string }>()
</script>

<template>
  <label class="row tap">
    <div class="txt"><span class="lb">{{ label }}</span><small v-if="hint">{{ hint }}</small></div>
    <input v-model="model" type="checkbox" class="switch">
  </label>
</template>
