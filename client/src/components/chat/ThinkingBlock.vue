<script setup lang="ts">
import { ref } from 'vue'
import { Brain, ChevronDown, ChevronRight } from 'lucide-vue-next'

defineProps<{
  thinking: string
}>()

const expanded = ref(false)
</script>

<template>
  <div class="rounded-lg border border-surface-700/50 bg-surface-800/30">
    <button
      class="w-full flex items-center gap-2 px-3 py-2 text-left text-sm"
      @click="expanded = !expanded"
    >
      <Brain class="w-4 h-4 text-purple-400 shrink-0" />
      <span class="text-purple-400 text-xs font-medium">Thinking</span>
      <component
        :is="expanded ? ChevronDown : ChevronRight"
        class="w-4 h-4 text-surface-500 ml-auto shrink-0"
      />
    </button>
    <div v-if="expanded" class="px-3 pb-3 border-t border-surface-700/30 pt-2">
      <pre class="text-xs text-surface-400 whitespace-pre-wrap font-mono">{{ thinking }}</pre>
    </div>
  </div>
</template>
