<script setup lang="ts">
import { computed } from 'vue'
import { COLORS } from '@/config'
import { r2, type Stats } from '@/lib/calc'

const p = defineProps<{ stats: Stats }>()
const items = computed(() => [
  { c: COLORS.ctl, l: 'Текущий контроль', v: p.stats.parts.ctl },
  { c: COLORS.att, l: 'Посещения', v: p.stats.parts.att },
  { c: COLORS.exam, l: 'Семестровый контроль', v: p.stats.parts.exam },
  { c: COLORS.ach, l: 'Достижения', v: p.stats.parts.ach },
  { c: COLORS.bonus, l: 'Дополнительно', v: p.stats.parts.bonus },
  { c: COLORS.potential, l: 'Ещё можно за КМ', v: p.stats.potential },
])
</script>

<template>
  <ul class="leg">
    <li v-for="i in items" :key="i.l"><i :style="{ background: i.c }" /><span>{{ i.l }}</span><b>{{ r2(i.v) }}</b></li>
  </ul>
</template>

<style scoped>
.leg { list-style: none; margin: .9rem 0 0; padding: 0; display: grid; grid-template-columns: 1fr 1fr; gap: .45rem 1rem; font-size: .8rem; }
li { display: flex; align-items: center; gap: .45rem; min-width: 0; }
li i { width: .7rem; height: .7rem; border-radius: 50%; flex: none; }
li span { flex: 1; color: var(--muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
</style>
