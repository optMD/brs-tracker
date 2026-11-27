<script setup lang="ts">
import { Check, Search } from 'lucide-vue-next'
import { computed, ref } from 'vue'
import { useUi } from '@/stores/ui'
import type { Opt } from '@/types'
import BottomSheet from './BottomSheet.vue'

const p = defineProps<{ title: string; options: Opt[]; value: string | number | null; pick: (v: string | number | null) => void }>()
const ui = useUi()
const q = ref('')
const list = computed(() => p.options.filter((o) => o.label.toLowerCase().includes(q.value.trim().toLowerCase())))
// группы идут в порядке появления
const groups = computed(() => {
  const m = new Map<string, Opt[]>()
  for (const o of list.value) m.set(o.group ?? '', [...(m.get(o.group ?? '') ?? []), o])
  return [...m.entries()]
})
</script>

<template>
  <BottomSheet :title="title" @close="ui.close()">
    <template #left><button class="tx" @click="ui.close()">Закрыть</button></template>
    <div v-if="options.length > 7" class="search"><Search :size="16" /><input v-model="q" placeholder="Поиск"></div>
    <section v-for="[g, items] in groups" :key="g" class="fg">
      <h4 v-if="g">{{ g }}</h4>
      <div class="card">
        <button v-for="o in items" :key="String(o.value)" class="row opt" @click="pick(o.value)">
          <div class="txt"><span class="lb">{{ o.label }}</span><small v-if="o.hint">{{ o.hint }}</small></div>
          <Check v-if="o.value === value" :size="18" class="chk" />
        </button>
      </div>
    </section>
    <p v-if="!list.length" class="muted empty">Ничего не найдено</p>
  </BottomSheet>
</template>

<style scoped>
.search { display: flex; align-items: center; gap: .5rem; background: var(--surface-2); border: 1px solid var(--line); border-radius: .8rem; padding: .5rem .8rem; margin-top: .6rem; }
.search input { flex: 1; background: none; border: 0; color: var(--fg); font-size: 16px; outline: none; }
.opt { width: 100%; text-align: left; }
.opt:active { background: var(--surface-2); }
.chk { color: var(--primary); }
.empty { text-align: center; padding: 1.5rem 0; }
</style>
