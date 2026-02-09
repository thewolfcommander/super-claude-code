<script setup lang="ts">
import { ref } from 'vue'
import {
  Terminal,
  FileText,
  Search,
  Edit3,
  Globe,
  ChevronDown,
  ChevronRight,
  CheckCircle,
  XCircle,
} from 'lucide-vue-next'

const props = defineProps<{
  toolName?: string
  toolUseId: string
  input?: Record<string, unknown>
  result?: string
  isError?: boolean
  isResult?: boolean
}>()

const expanded = ref(false)

const toolIcons: Record<string, any> = {
  Bash: Terminal,
  Read: FileText,
  Grep: Search,
  Glob: Search,
  Edit: Edit3,
  Write: Edit3,
  WebFetch: Globe,
  WebSearch: Globe,
}

function getIcon() {
  if (props.toolName) return toolIcons[props.toolName] || Terminal
  return props.isError ? XCircle : CheckCircle
}

function formatInput(input: Record<string, unknown>): string {
  if (input.command) return String(input.command)
  if (input.file_path) return String(input.file_path)
  if (input.pattern) return String(input.pattern)
  return JSON.stringify(input, null, 2)
}
</script>

<template>
  <div
    class="rounded-lg border text-sm"
    :class="[
      isResult
        ? isError
          ? 'border-error-500/30 bg-error-500/5'
          : 'border-success-500/30 bg-success-500/5'
        : 'border-surface-700 bg-surface-800/50',
    ]"
  >
    <button
      class="w-full flex items-center gap-2 px-3 py-2 text-left"
      @click="expanded = !expanded"
    >
      <component
        :is="getIcon()"
        class="w-4 h-4 shrink-0"
        :class="[
          isResult
            ? isError ? 'text-error-500' : 'text-success-500'
            : 'text-accent-400',
        ]"
      />
      <span class="text-surface-300 font-mono text-xs truncate flex-1">
        <template v-if="!isResult">
          {{ toolName }}
          <span v-if="input" class="text-surface-500 ml-1">
            {{ formatInput(input).substring(0, 60) }}{{ formatInput(input).length > 60 ? '...' : '' }}
          </span>
        </template>
        <template v-else>
          {{ isError ? 'Error' : 'Result' }}
        </template>
      </span>
      <component
        :is="expanded ? ChevronDown : ChevronRight"
        class="w-4 h-4 text-surface-500 shrink-0"
      />
    </button>

    <div v-if="expanded" class="px-3 pb-3 border-t border-surface-700/50 mt-0 pt-2">
      <template v-if="!isResult && input">
        <pre class="text-xs text-surface-400 overflow-x-auto font-mono whitespace-pre-wrap">{{ JSON.stringify(input, null, 2) }}</pre>
      </template>
      <template v-if="isResult && result">
        <pre class="text-xs overflow-x-auto font-mono whitespace-pre-wrap max-h-64 overflow-y-auto" :class="isError ? 'text-error-500' : 'text-surface-400'">{{ result }}</pre>
      </template>
    </div>
  </div>
</template>
