<script setup lang="ts">
import { useUsageStore } from '@/stores/usage'
import { useChatStore } from '@/stores/chat'
import { useWebSocket } from '@/composables/useWebSocket'
import { DollarSign, Hash, Zap } from 'lucide-vue-next'

const usageStore = useUsageStore()
const chatStore = useChatStore()
const { connectionState } = useWebSocket()
</script>

<template>
  <footer class="h-8 bg-surface-900 border-t border-surface-800 flex items-center px-4 gap-4 text-xs text-surface-500 shrink-0">
    <div class="flex items-center gap-1">
      <DollarSign class="w-3 h-3" />
      <span>{{ usageStore.formattedCost }}</span>
    </div>
    <div class="flex items-center gap-1">
      <Hash class="w-3 h-3" />
      <span>{{ usageStore.totalTokens.toLocaleString() }} tokens</span>
    </div>
    <div v-if="chatStore.isStreaming" class="flex items-center gap-1 text-accent-400">
      <Zap class="w-3 h-3 animate-pulse" />
      <span>Streaming...</span>
    </div>
    <div class="flex-1" />
    <span>
      {{ connectionState === 'connected' ? 'Connected' : connectionState }}
    </span>
  </footer>
</template>
