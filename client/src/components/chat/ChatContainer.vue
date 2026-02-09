<script setup lang="ts">
import { ref, watch, nextTick } from 'vue'
import { useChatStore } from '@/stores/chat'
import ChatMessage from './ChatMessage.vue'
import { MessageSquare } from 'lucide-vue-next'

const chatStore = useChatStore()
const scrollRef = ref<HTMLDivElement>()

// Auto-scroll to bottom on new messages
watch(
  () => chatStore.messages.length,
  async () => {
    await nextTick()
    if (scrollRef.value) {
      scrollRef.value.scrollTop = scrollRef.value.scrollHeight
    }
  }
)
</script>

<template>
  <div ref="scrollRef" class="flex-1 overflow-y-auto">
    <!-- Empty state -->
    <div
      v-if="chatStore.messages.length === 0"
      class="flex flex-col items-center justify-center h-full text-surface-500"
    >
      <div class="w-16 h-16 rounded-2xl bg-surface-800 flex items-center justify-center mb-4">
        <MessageSquare class="w-8 h-8 text-surface-600" />
      </div>
      <h3 class="text-lg font-medium text-surface-300 mb-1">Claude Code Dashboard</h3>
      <p class="text-sm max-w-md text-center">
        Start a conversation with Claude Code. Set your project directory above, then send a message.
      </p>
    </div>

    <!-- Messages -->
    <div v-else class="divide-y divide-surface-800/50">
      <ChatMessage
        v-for="message in chatStore.messages"
        :key="message.id"
        :message="message"
      />
    </div>
  </div>
</template>
