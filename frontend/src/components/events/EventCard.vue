<script setup lang="ts">
// Карточка события: слева цвет дисциплины, справа сколько осталось
import { CalendarRange, Flag, GraduationCap, Layers } from 'lucide-vue-next'
import { computed } from 'vue'
import { badge, windowBar, type EvItem } from '@/lib/events'
import { fmtRange, fmtShort } from '@/lib/dates'

const p = defineProps<{ item: EvItem; flags: boolean; showSubject?: boolean }>()
defineEmits<{ open: [] }>()
const b = computed(() => badge(p.item))
const bar = computed(() => windowBar(p.item))
const range = computed(() => fmtRange(p.item.start, p.item.end))
</script>

<template>
  <button class="ev" :class="[b.tone, { done: item.state !== 'open' }]" :style="{ '--c': item.color }" @click="$emit('open')">
    <div class="main">
      <b class="title">{{ item.title }}</b>
      <span class="meta">
        <span v-if="showSubject" class="subj">{{ item.subject }}</span>
        <span v-if="range" class="m"><CalendarRange :size="12" />{{ range }}</span>
        <span v-if="flags && item.flag" class="m flag"><Flag :size="12" />{{ fmtShort(item.flag) }}</span>
        <span v-if="item.prep === 'big' && item.state === 'open'" class="m big"><Layers :size="12" />большое</span>
        <span v-if="item.prep === 'class'" class="m"><GraduationCap :size="12" />на паре</span>
        <span v-if="item.points && item.points !== '–/0'" class="m">{{ item.points }}</span>
      </span>
      <span v-if="bar" class="line"><i :style="{ width: bar.fill * 100 + '%' }" /><Flag v-if="flags && bar.flag !== null" :size="11" class="fl" :style="{ left: bar.flag * 100 + '%' }" /></span>
    </div>
    <div class="cd"><b>{{ b.big }}</b><small>{{ b.small }}</small></div>
  </button>
</template>

<style scoped>
.ev { position: relative; display: flex; align-items: center; gap: .7rem; width: 100%; text-align: left; padding: .6rem .8rem .6rem 1rem; margin-bottom: .4rem; background: linear-gradient(90deg, color-mix(in srgb, var(--c) 16%, var(--surface)), var(--surface) 60%); border: 1px solid var(--line); border-radius: .9rem; overflow: hidden; }
.ev::before { content: ''; position: absolute; left: 0; top: 0; bottom: 0; width: .3rem; background: var(--c); }
.ev:active { transform: scale(.985); }
.ev.done { opacity: .55; }
.main { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: .15rem; }
.title { font-weight: 600; font-size: .95rem; line-height: 1.2; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.meta { display: flex; flex-wrap: wrap; gap: .1rem .6rem; font-size: .72rem; color: var(--muted); }
.m { display: inline-flex; align-items: center; gap: .2rem; white-space: nowrap; }
.m.flag { color: var(--warn); } .m.big { color: var(--primary); }
.subj { max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.line { position: relative; display: block; height: .25rem; margin-top: .2rem; border-radius: .2rem; background: #ffffff14; }
.line i { display: block; height: 100%; border-radius: .2rem; background: var(--c); }
.line .fl { position: absolute; top: -.45rem; margin-left: -.35rem; color: var(--warn); fill: var(--warn); }
.cd { flex: none; text-align: right; min-width: 4.2rem; line-height: 1.15; }
.cd b { display: block; font-size: 1.05rem; }
.cd small { font-size: .7rem; }
.warn .cd b { color: var(--warn); } .bad .cd b { color: var(--danger); } .info .cd b { color: var(--primary); } .ok .cd b { color: var(--ok); }
.bad { border-color: #ff5d6355; }
</style>
