<script setup lang="ts">
import { ref } from 'vue'
import { Send, Square } from 'lucide-vue-next'
import { useChatStore } from '@/stores/chat'
import { useSettingsStore } from '@/stores/settings'

const emit = defineEmits<{
  send: [text: string]
  interrupt: []
}>()

const chatStore = useChatStore()
const settingsStore = useSettingsStore()
const input = ref('')
const textareaRef = ref<HTMLTextAreaElement>()

function handleSend() {
  const text = input.value.trim()
  if (!text || chatStore.isStreaming || !settingsStore.cliReady) return
  emit('send', text)
  input.value = ''
  // Reset textarea height
  if (textareaRef.value) {
    textareaRef.value.style.height = 'auto'
  }
}

function handleKeydown(e: KeyboardEvent) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    if (chatStore.isStreaming) {
      emit('interrupt')
    } else {
      handleSend()
    }
  }
}

function autoResize(e: Event) {
  const el = e.target as HTMLTextAreaElement
  el.style.height = 'auto'
  el.style.height = Math.min(el.scrollHeight, 200) + 'px'
}
</script>

<template>
  <div class="border-t border-surface-800 bg-surface-900 p-4">
    <div class="flex items-end gap-3">
      <textarea
        ref="textareaRef"
        v-model="input"
        rows="1"
        class="flex-1 bg-surface-800 border border-surface-700 rounded-lg px-4 py-3 text-sm text-surface-100 placeholder-surface-500 resize-none focus:outline-none focus:border-accent-500 transition-colors"
        :placeholder="settingsStore.cliReady ? 'Send a message... (Enter to send, Shift+Enter for new line)' : 'Claude CLI not ready — check Settings'"
        :disabled="!settingsStore.cliReady"
        @keydown="handleKeydown"
        @input="autoResize"
      />
      <button
        v-if="chatStore.isStreaming"
        class="p-3 rounded-lg bg-error-500 text-white hover:bg-red-600 transition-colors shrink-0"
        @click="emit('interrupt')"
        title="Stop generation"
      >
        <Square class="w-5 h-5" />
      </button>
      <button
        v-else
        class="p-3 rounded-lg bg-accent-500 text-white hover:bg-accent-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed shrink-0"
        :disabled="!input.trim() || !settingsStore.cliReady"
        @click="handleSend"
        title="Send message"
      >
        <Send class="w-5 h-5" />
      </button>
    </div>
    <p class="text-xs text-surface-500 mt-2">
      Press Enter to send, Shift+Enter for new line
    </p>
  </div>
</template>
