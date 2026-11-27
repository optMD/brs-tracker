<script setup lang="ts">
import { LoaderCircle } from 'lucide-vue-next'
defineProps<{ busy: boolean; label?: string }>()
</script>

<template>
  <button class="tx" :disabled="busy" @click="$emit('click')">
    <LoaderCircle v-if="busy" :size="16" class="spin" />{{ busy ? 'Сохраняю' : (label ?? 'Готово') }}
  </button>
</template>
