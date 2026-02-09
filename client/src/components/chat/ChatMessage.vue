<script setup lang="ts">
import { User, Bot, AlertCircle } from 'lucide-vue-next'
import type { ChatMessage } from '@/types/chat'
import MarkdownRenderer from '@/components/common/MarkdownRenderer.vue'
import ToolUseCard from './ToolUseCard.vue'
import ThinkingBlock from './ThinkingBlock.vue'

const props = defineProps<{
  message: ChatMessage
}>()
</script>

<template>
  <div
    class="flex gap-3 py-4 px-4"
    :class="{
      'bg-surface-900/50': message.role === 'assistant',
    }"
  >
    <!-- Avatar -->
    <div
      class="w-8 h-8 rounded-lg flex items-center justify-center shrink-0"
      :class="{
        'bg-accent-500/20 text-accent-400': message.role === 'user',
        'bg-surface-700 text-surface-300': message.role === 'assistant',
        'bg-error-500/20 text-error-500': message.role === 'system',
      }"
    >
      <User v-if="message.role === 'user'" class="w-4 h-4" />
      <Bot v-else-if="message.role === 'assistant'" class="w-4 h-4" />
      <AlertCircle v-else class="w-4 h-4" />
    </div>

    <!-- Content -->
    <div class="flex-1 min-w-0 space-y-2">
      <div class="flex items-center gap-2 mb-1">
        <span class="text-xs font-medium" :class="{
          'text-accent-400': message.role === 'user',
          'text-surface-300': message.role === 'assistant',
          'text-error-500': message.role === 'system',
        }">
          {{ message.role === 'user' ? 'You' : message.role === 'assistant' ? 'Claude' : 'System' }}
        </span>
        <span class="text-xs text-surface-600">
          {{ new Date(message.timestamp).toLocaleTimeString() }}
        </span>
        <span v-if="message.costUsd" class="text-xs text-surface-500">
          ${{ message.costUsd.toFixed(4) }}
        </span>
      </div>

      <template v-for="(block, index) in message.content" :key="index">
        <MarkdownRenderer
          v-if="block.type === 'text'"
          :content="block.text"
        />
        <ThinkingBlock
          v-else-if="block.type === 'thinking'"
          :thinking="block.thinking"
        />
        <ToolUseCard
          v-else-if="block.type === 'tool_use'"
          :tool-name="block.toolName"
          :tool-use-id="block.toolUseId"
          :input="block.input"
        />
        <ToolUseCard
          v-else-if="block.type === 'tool_result'"
          :tool-use-id="block.toolUseId"
          :result="block.content"
          :is-error="block.isError"
          is-result
        />
      </template>

      <!-- Streaming indicator -->
      <div v-if="message.isStreaming" class="flex items-center gap-1 text-accent-400">
        <div class="flex gap-1">
          <span class="w-1.5 h-1.5 rounded-full bg-accent-400 animate-bounce" style="animation-delay: 0ms" />
          <span class="w-1.5 h-1.5 rounded-full bg-accent-400 animate-bounce" style="animation-delay: 150ms" />
          <span class="w-1.5 h-1.5 rounded-full bg-accent-400 animate-bounce" style="animation-delay: 300ms" />
        </div>
      </div>
    </div>
  </div>
</template>
