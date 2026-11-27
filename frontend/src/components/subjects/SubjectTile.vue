<script setup lang="ts">
import { CircleCheck, Clock, Flame } from 'lucide-vue-next'
import { computed } from 'vue'
import { GOAL_LABEL, TOTAL } from '@/config'
import { r2, type Stats } from '@/lib/calc'
import { daysFromToday, fmtShort } from '@/lib/dates'
import { useUi } from '@/stores/ui'
import type { Subject } from '@/types'
import ScoreBar from './ScoreBar.vue'

const p = defineProps<{ subject: Subject; stats: Stats }>()
const ui = useUi()
const dueTone = computed(() => {
  if (!p.stats.due) return ''
  const n = daysFromToday(p.stats.due)
  return n < 0 ? 'bad' : n <= 3 ? 'warn' : ''
})
</script>

<template>
  <button class="tile" :class="[stats.secured ? 'secured' : stats.hot ? 'hot' : '']" @click="ui.open('subject', { id: subject.id })">
    <div class="top">
      <span class="chip">{{ subject.kind }}</span>
      <CircleCheck v-if="stats.secured" :size="20" class="ok" />
      <Flame v-else-if="stats.hot" :size="20" class="bad" />
    </div>
    <h3>{{ subject.name }}</h3>
    <div class="bottom">
      <span v-if="stats.due && !stats.secured" class="chip" :class="dueTone"><Clock :size="12" />{{ fmtShort(stats.due) }}</span>
      <span v-else class="chip" :class="{ ok: stats.secured }">{{ stats.secured ? 'Закрыта' : 'Сроков нет' }}</span>
      <ScoreBar mini :subject="subject" :stats="stats" />
      <div class="nums"><b>{{ r2(stats.now) }}</b><small> из {{ TOTAL }} · цель {{ GOAL_LABEL[subject.goal] }}</small></div>
    </div>
  </button>
</template>

<style scoped>
.tile { display: flex; flex-direction: column; gap: .5rem; min-height: 10.5rem; padding: .9rem; text-align: left; background: var(--surface); border: 1px solid var(--line); border-radius: 1.2rem; transition: transform .1s; }
.tile.hot { border-color: #ff5d6366; }
.tile.secured { opacity: .65; }
.top { display: flex; align-items: center; justify-content: space-between; }
h3 { font-size: 1rem; line-height: 1.25; flex: 1; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }
.bottom { display: flex; flex-direction: column; gap: .55rem; align-items: flex-start; width: 100%; }
.nums { font-size: .95rem; line-height: 1.2; }
.nums small { font-size: .72rem; }
</style>
