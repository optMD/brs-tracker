<script setup lang="ts">
defineProps<{ title?: string; hint?: string }>()
</script>

<template>
  <section class="fg">
    <h4 v-if="title">{{ title }}</h4>
    <div class="card"><slot /></div>
    <p v-if="hint" class="hint">{{ hint }}</p>
  </section>
</template>
