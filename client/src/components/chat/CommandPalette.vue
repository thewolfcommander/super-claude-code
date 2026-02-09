<script setup lang="ts">
import { ref, computed, watch, nextTick } from 'vue'
import { Search, Wrench, Workflow } from 'lucide-vue-next'
import type { SlashCommand } from '@/types/command'
import { useCommandsStore } from '@/stores/commands'

const props = defineProps<{
  query: string
  visible: boolean
}>()

const emit = defineEmits<{
  select: [command: SlashCommand]
  close: []
}>()

const commandsStore = useCommandsStore()
const selectedIndex = ref(0)
const listRef = ref<HTMLElement>()

const filtered = computed(() => {
  return commandsStore.search(props.query)
})

// Group results by subcategory
const grouped = computed(() => {
  const groups: { label: string; commands: SlashCommand[] }[] = []
  const seen = new Map<string, SlashCommand[]>()

  for (const cmd of filtered.value) {
    const key = cmd.subcategoryLabel
    if (!seen.has(key)) {
      seen.set(key, [])
    }
    seen.get(key)!.push(cmd)
  }

  for (const [label, commands] of seen) {
    groups.push({ label, commands })
  }

  return groups
})

// Flat list for keyboard navigation
const flatList = computed(() => filtered.value)

watch(() => props.query, () => {
  selectedIndex.value = 0
})

watch(() => props.visible, (v) => {
  if (v) {
    selectedIndex.value = 0
    commandsStore.fetchCommands()
  }
})

function handleKeydown(e: KeyboardEvent): boolean {
  if (!props.visible || flatList.value.length === 0) return false

  if (e.key === 'ArrowDown') {
    e.preventDefault()
    selectedIndex.value = (selectedIndex.value + 1) % flatList.value.length
    scrollToSelected()
    return true
  }
  if (e.key === 'ArrowUp') {
    e.preventDefault()
    selectedIndex.value = (selectedIndex.value - 1 + flatList.value.length) % flatList.value.length
    scrollToSelected()
    return true
  }
  if (e.key === 'Enter' || e.key === 'Tab') {
    e.preventDefault()
    emit('select', flatList.value[selectedIndex.value])
    return true
  }
  if (e.key === 'Escape') {
    e.preventDefault()
    emit('close')
    return true
  }
  return false
}

function scrollToSelected() {
  nextTick(() => {
    const el = listRef.value?.querySelector(`[data-index="${selectedIndex.value}"]`)
    el?.scrollIntoView({ block: 'nearest' })
  })
}

defineExpose({ handleKeydown })
</script>

<template>
  <Transition
    enter-active-class="transition duration-100 ease-out"
    enter-from-class="opacity-0 translate-y-2"
    enter-to-class="opacity-100 translate-y-0"
    leave-active-class="transition duration-75 ease-in"
    leave-from-class="opacity-100 translate-y-0"
    leave-to-class="opacity-0 translate-y-2"
  >
    <div
      v-if="visible && flatList.length > 0"
      ref="listRef"
      class="absolute bottom-full left-0 right-0 mb-2 max-h-80 overflow-y-auto bg-surface-900 border border-surface-700 rounded-lg shadow-xl z-50"
    >
      <!-- Search hint -->
      <div class="flex items-center gap-2 px-3 py-2 border-b border-surface-800 text-xs text-surface-500">
        <Search class="w-3 h-3" />
        <span v-if="query">
          {{ flatList.length }} command{{ flatList.length !== 1 ? 's' : '' }} matching "<span class="text-surface-300">{{ query }}</span>"
        </span>
        <span v-else>Type to filter {{ flatList.length }} commands — <kbd class="px-1 bg-surface-800 rounded text-surface-400">↑↓</kbd> navigate, <kbd class="px-1 bg-surface-800 rounded text-surface-400">Enter</kbd> select, <kbd class="px-1 bg-surface-800 rounded text-surface-400">Esc</kbd> close</span>
      </div>

      <div v-for="group in grouped" :key="group.label">
        <div class="px-3 py-1.5 text-[10px] font-semibold uppercase tracking-wider text-surface-500 bg-surface-850 sticky top-0">
          {{ group.label }}
        </div>
        <button
          v-for="cmd in group.commands"
          :key="cmd.name"
          :data-index="flatList.indexOf(cmd)"
          class="w-full flex items-center gap-3 px-3 py-2 text-left transition-colors"
          :class="flatList.indexOf(cmd) === selectedIndex ? 'bg-accent-500/10 text-surface-100' : 'text-surface-300 hover:bg-surface-800'"
          @click="emit('select', cmd)"
          @mouseenter="selectedIndex = flatList.indexOf(cmd)"
        >
          <span class="text-base w-6 text-center shrink-0">{{ cmd.icon }}</span>
          <div class="flex-1 min-w-0">
            <div class="flex items-center gap-2">
              <span class="text-sm font-medium font-mono">/{{ cmd.name }}</span>
              <component
                :is="cmd.category === 'workflows' ? Workflow : Wrench"
                class="w-3 h-3 text-surface-600"
              />
            </div>
            <div class="text-xs text-surface-500 truncate">{{ cmd.description }}</div>
          </div>
          <span
            v-if="cmd.hasArguments"
            class="text-[10px] text-surface-600 bg-surface-800 px-1.5 py-0.5 rounded shrink-0"
          >
            + args
          </span>
        </button>
      </div>
    </div>
  </Transition>
</template>
