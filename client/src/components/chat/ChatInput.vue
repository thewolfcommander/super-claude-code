<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { Send, Square, Slash } from 'lucide-vue-next'
import { useChatStore } from '@/stores/chat'
import { useSettingsStore } from '@/stores/settings'
import { useCommandsStore } from '@/stores/commands'
import CommandPalette from './CommandPalette.vue'
import type { SlashCommand } from '@/types/command'

const emit = defineEmits<{
  send: [text: string]
  interrupt: []
}>()

const chatStore = useChatStore()
const settingsStore = useSettingsStore()
const commandsStore = useCommandsStore()
const input = ref('')
const textareaRef = ref<HTMLTextAreaElement>()
const paletteRef = ref<InstanceType<typeof CommandPalette>>()

// Command palette state
const showPalette = ref(false)
const activeCommand = ref<SlashCommand | null>(null)

const commandQuery = computed(() => {
  const text = input.value
  if (!text.startsWith('/')) return ''
  // Extract the command name being typed (everything after / up to the first space)
  const spaceIdx = text.indexOf(' ')
  if (spaceIdx === -1) return text.slice(1)
  return text.slice(1, spaceIdx)
})

// Show palette when input starts with / and no command is locked in yet
watch(input, (val) => {
  if (val.startsWith('/') && !activeCommand.value) {
    showPalette.value = true
    commandsStore.fetchCommands()
  } else if (!val.startsWith('/')) {
    showPalette.value = false
    activeCommand.value = null
  }
})

function selectCommand(cmd: SlashCommand) {
  activeCommand.value = cmd
  showPalette.value = false

  if (!cmd.hasArguments) {
    // No arguments needed — send immediately
    const prompt = commandsStore.resolvePrompt(cmd, '')
    emit('send', prompt)
    input.value = ''
    activeCommand.value = null
    if (textareaRef.value) textareaRef.value.style.height = 'auto'
  } else {
    // Set input to command + space for argument entry
    input.value = `/${cmd.name} `
    textareaRef.value?.focus()
  }
}

function handleSend() {
  const text = input.value.trim()
  if (!text || chatStore.isStreaming || !settingsStore.cliReady) return

  let prompt: string

  if (activeCommand.value) {
    // Extract the arguments part (after "/command-name ")
    const prefix = `/${activeCommand.value.name} `
    const args = text.startsWith(prefix) ? text.slice(prefix.length).trim() : text
    prompt = commandsStore.resolvePrompt(activeCommand.value, args)
    activeCommand.value = null
  } else if (text.startsWith('/')) {
    // Try to match a command even without palette selection
    const spaceIdx = text.indexOf(' ')
    const cmdName = spaceIdx === -1 ? text.slice(1) : text.slice(1, spaceIdx)
    const cmd = commandsStore.getByName(cmdName)
    if (cmd) {
      const args = spaceIdx === -1 ? '' : text.slice(spaceIdx + 1).trim()
      prompt = commandsStore.resolvePrompt(cmd, args)
    } else {
      prompt = text
    }
  } else {
    prompt = text
  }

  emit('send', prompt)
  input.value = ''
  activeCommand.value = null
  if (textareaRef.value) {
    textareaRef.value.style.height = 'auto'
  }
}

function handleKeydown(e: KeyboardEvent) {
  // Let the palette handle navigation keys first
  if (showPalette.value && paletteRef.value?.handleKeydown(e)) {
    return
  }

  if (e.key === 'Escape' && activeCommand.value) {
    e.preventDefault()
    activeCommand.value = null
    input.value = ''
    return
  }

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

function togglePalette() {
  if (showPalette.value) {
    showPalette.value = false
  } else {
    input.value = '/'
    showPalette.value = true
    commandsStore.fetchCommands()
    textareaRef.value?.focus()
  }
}
</script>

<template>
  <div class="border-t border-surface-800 bg-surface-900 p-4">
    <!-- Active command badge -->
    <div v-if="activeCommand" class="flex items-center gap-2 mb-2 px-1">
      <span class="inline-flex items-center gap-1.5 text-xs bg-accent-500/10 text-accent-400 border border-accent-500/20 rounded-full px-2.5 py-1">
        <span>{{ activeCommand.icon }}</span>
        <span class="font-mono font-medium">/{{ activeCommand.name }}</span>
      </span>
      <span class="text-xs text-surface-500">Enter your arguments below</span>
      <button
        class="ml-auto text-xs text-surface-500 hover:text-surface-300 transition-colors"
        @click="activeCommand = null; input = ''"
      >
        Cancel
      </button>
    </div>

    <div class="relative">
      <!-- Command Palette -->
      <CommandPalette
        ref="paletteRef"
        :query="commandQuery"
        :visible="showPalette"
        @select="selectCommand"
        @close="showPalette = false; input = ''"
      />

      <div class="flex items-end gap-3">
        <!-- Slash command button -->
        <button
          class="p-3 rounded-lg transition-colors shrink-0"
          :class="showPalette ? 'bg-accent-500/10 text-accent-400' : 'bg-surface-800 text-surface-400 hover:text-surface-200 hover:bg-surface-700'"
          title="Slash commands"
          @click="togglePalette"
        >
          <Slash class="w-5 h-5" />
        </button>

        <textarea
          ref="textareaRef"
          v-model="input"
          rows="1"
          class="flex-1 bg-surface-800 border border-surface-700 rounded-lg px-4 py-3 text-sm text-surface-100 placeholder-surface-500 resize-none focus:outline-none focus:border-accent-500 transition-colors"
          :placeholder="activeCommand
            ? `Describe what you need for /${activeCommand.name}...`
            : settingsStore.cliReady
              ? 'Send a message or type / for commands...'
              : 'Claude CLI not ready — check Settings'"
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
    </div>
    <p class="text-xs text-surface-500 mt-2">
      Press <kbd class="px-1 bg-surface-800 rounded text-surface-400">Enter</kbd> to send, <kbd class="px-1 bg-surface-800 rounded text-surface-400">Shift+Enter</kbd> for new line, <kbd class="px-1 bg-surface-800 rounded text-surface-400">/</kbd> for commands
    </p>
  </div>
</template>
