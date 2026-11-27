<script setup lang="ts">
const model = defineModel<string>({ required: true })
defineProps<{ options: { value: string; label: string }[] }>()
</script>

<template>
  <div class="row"><div class="seg">
    <button v-for="o in options" :key="o.value" type="button" :class="{ on: model === o.value }" @click="model = o.value">{{ o.label }}</button>
  </div></div>
</template>
