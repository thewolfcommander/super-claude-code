<script setup lang="ts">
import { ref } from 'vue'
import { FolderOpen, Wifi, WifiOff, Terminal, ShieldCheck, ShieldAlert } from 'lucide-vue-next'
import { useWebSocket } from '@/composables/useWebSocket'
import { useSettingsStore } from '@/stores/settings'
import { useProjectStore } from '@/stores/project'

const { connectionState } = useWebSocket()
const settingsStore = useSettingsStore()
const projectStore = useProjectStore()

const showDirInput = ref(false)
const dirInput = ref(projectStore.projectDir || '')

function setDir() {
  if (dirInput.value.trim()) {
    projectStore.setProjectDir(dirInput.value.trim())
    settingsStore.projectDir = dirInput.value.trim()
    settingsStore.saveToStorage()
  }
  showDirInput.value = false
}

function modelLabel(id: string): string {
  if (id.includes('opus')) return 'Opus 4.6'
  if (id.includes('sonnet')) return 'Sonnet 4.5'
  if (id.includes('haiku')) return 'Haiku 4.5'
  return id.split('-').slice(-1)[0]
}
</script>

<template>
  <header class="h-14 bg-surface-900 border-b border-surface-800 flex items-center px-4 gap-4 shrink-0">
    <!-- Project directory -->
    <div class="flex items-center gap-2 flex-1 min-w-0">
      <FolderOpen class="w-4 h-4 text-surface-400 shrink-0" />
      <template v-if="showDirInput">
        <input
          v-model="dirInput"
          type="text"
          class="flex-1 bg-surface-800 border border-surface-700 rounded px-2 py-1 text-sm text-surface-100 focus:outline-none focus:border-accent-500"
          placeholder="/path/to/project"
          @keyup.enter="setDir"
          @blur="showDirInput = false"
          autofocus
        />
      </template>
      <template v-else>
        <button
          class="text-sm text-surface-300 hover:text-surface-100 truncate text-left"
          @click="showDirInput = true; dirInput = projectStore.projectDir"
        >
          {{ projectStore.projectDir || 'Click to set project directory...' }}
        </button>
      </template>
    </div>

    <!-- Model badge -->
    <span class="px-2 py-1 text-xs rounded bg-surface-800 text-accent-400 font-mono shrink-0">
      {{ modelLabel(settingsStore.model) }}
    </span>

    <!-- CLI status badge -->
    <div
      class="flex items-center gap-1.5 px-2 py-1 rounded text-xs shrink-0"
      :class="{
        'bg-success-500/10 text-success-500': settingsStore.cliReady,
        'bg-error-500/10 text-error-500': settingsStore.cliStatus.installed && !settingsStore.cliStatus.authenticated,
        'bg-surface-800 text-surface-500': !settingsStore.cliStatus.installed,
      }"
      :title="settingsStore.cliStatus.path || 'Claude CLI not found'"
    >
      <component
        :is="settingsStore.cliReady ? ShieldCheck : settingsStore.cliStatus.installed ? ShieldAlert : Terminal"
        class="w-3.5 h-3.5"
      />
      <span class="hidden sm:inline">
        <template v-if="settingsStore.cliReady">CLI</template>
        <template v-else-if="settingsStore.cliStatus.installed">Not authed</template>
        <template v-else>No CLI</template>
      </span>
      <span v-if="settingsStore.cliStatus.version" class="hidden md:inline text-surface-500">
        {{ settingsStore.cliStatus.version }}
      </span>
    </div>

    <!-- WebSocket connection status -->
    <div class="flex items-center gap-1.5 shrink-0">
      <div
        class="w-2 h-2 rounded-full"
        :class="{
          'bg-success-500': connectionState === 'connected',
          'bg-warning-500 animate-pulse': connectionState === 'connecting' || connectionState === 'reconnecting',
          'bg-error-500': connectionState === 'disconnected',
        }"
      />
      <component
        :is="connectionState === 'connected' ? Wifi : WifiOff"
        class="w-4 h-4"
        :class="connectionState === 'connected' ? 'text-success-500' : 'text-surface-500'"
      />
    </div>
  </header>
</template>
