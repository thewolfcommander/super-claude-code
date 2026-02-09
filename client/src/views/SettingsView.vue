<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { Save, RefreshCw, Server, Wifi, WifiOff, Terminal } from 'lucide-vue-next'
import { useSettingsStore } from '@/stores/settings'
import { useWebSocket } from '@/composables/useWebSocket'
import BaseButton from '@/components/common/BaseButton.vue'
import type { PermissionMode } from '@/types/settings'

const settingsStore = useSettingsStore()
const { connectionState } = useWebSocket()

const serverUrl = computed(() => window.location.origin)
const wsUrl = computed(() => {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  return `${protocol}//${window.location.host}/ws/chat`
})

onMounted(() => {
  settingsStore.fetchModels()
  settingsStore.fetchTools()
})

function save() {
  settingsStore.saveConfig()
  settingsStore.saveToStorage()
}

const permissionModes: { value: PermissionMode; label: string; desc: string }[] = [
  { value: 'default', label: 'Default', desc: 'Asks for approval on each action' },
  { value: 'plan', label: 'Plan Mode', desc: 'Shows what Claude would do without executing' },
  { value: 'acceptEdits', label: 'Accept Edits', desc: 'Auto-approve file edits' },
  { value: 'bypassPermissions', label: 'Bypass All', desc: 'No approval needed (use with caution)' },
]
</script>

<template>
  <div class="h-full overflow-y-auto p-6">
    <div class="max-w-2xl mx-auto">
      <div class="flex items-center justify-between mb-6">
        <h2 class="text-xl font-semibold">Settings</h2>
        <BaseButton @click="save">
          <Save class="w-4 h-4" />
          Save
        </BaseButton>
      </div>

      <div class="space-y-6">
        <!-- Connection Details -->
        <section class="bg-surface-900 border border-surface-800 rounded-lg p-5">
          <div class="flex items-center justify-between mb-4">
            <h3 class="text-sm font-medium text-surface-200">Connection Details</h3>
            <BaseButton size="sm" variant="secondary" @click="settingsStore.refreshCliStatus()">
              <RefreshCw class="w-3.5 h-3.5" />
              Refresh
            </BaseButton>
          </div>

          <div class="space-y-1">
            <!-- Backend Server -->
            <div class="flex items-start gap-3 px-3 py-3 rounded-lg hover:bg-surface-800/50 transition-colors">
              <div class="mt-0.5">
                <div
                  class="w-2.5 h-2.5 rounded-full shrink-0"
                  :class="settingsStore.serverReachable ? 'bg-success-500' : 'bg-error-500'"
                />
              </div>
              <div class="flex-1 min-w-0">
                <div class="flex items-center justify-between">
                  <div class="flex items-center gap-2">
                    <Server class="w-4 h-4 text-surface-400" />
                    <span class="text-sm font-medium text-surface-200">Backend Server</span>
                  </div>
                  <span
                    class="text-xs font-medium"
                    :class="settingsStore.serverReachable ? 'text-success-500' : 'text-error-500'"
                  >
                    {{ settingsStore.serverReachable ? 'Connected' : 'Unreachable' }}
                  </span>
                </div>
                <div class="text-xs text-surface-500 font-mono mt-1 ml-6">
                  {{ serverUrl }}
                </div>
              </div>
            </div>

            <!-- WebSocket -->
            <div class="flex items-start gap-3 px-3 py-3 rounded-lg hover:bg-surface-800/50 transition-colors">
              <div class="mt-0.5">
                <div
                  class="w-2.5 h-2.5 rounded-full shrink-0"
                  :class="{
                    'bg-success-500': connectionState === 'connected',
                    'bg-warning-500 animate-pulse': connectionState === 'connecting' || connectionState === 'reconnecting',
                    'bg-error-500': connectionState === 'disconnected',
                  }"
                />
              </div>
              <div class="flex-1 min-w-0">
                <div class="flex items-center justify-between">
                  <div class="flex items-center gap-2">
                    <component :is="connectionState === 'connected' ? Wifi : WifiOff" class="w-4 h-4 text-surface-400" />
                    <span class="text-sm font-medium text-surface-200">WebSocket</span>
                  </div>
                  <span
                    class="text-xs font-medium"
                    :class="{
                      'text-success-500': connectionState === 'connected',
                      'text-warning-500': connectionState === 'connecting' || connectionState === 'reconnecting',
                      'text-error-500': connectionState === 'disconnected',
                    }"
                  >
                    {{ connectionState === 'connected' ? 'Connected' : connectionState === 'disconnected' ? 'Disconnected' : 'Connecting...' }}
                  </span>
                </div>
                <div class="text-xs text-surface-500 font-mono mt-1 ml-6">
                  {{ wsUrl }}
                </div>
              </div>
            </div>

            <!-- Claude CLI -->
            <div class="flex items-start gap-3 px-3 py-3 rounded-lg hover:bg-surface-800/50 transition-colors">
              <div class="mt-0.5">
                <div
                  class="w-2.5 h-2.5 rounded-full shrink-0"
                  :class="{
                    'bg-success-500': settingsStore.cliReady,
                    'bg-warning-500': settingsStore.cliStatus.installed && !settingsStore.cliStatus.authenticated,
                    'bg-error-500': !settingsStore.cliStatus.installed,
                  }"
                />
              </div>
              <div class="flex-1 min-w-0">
                <div class="flex items-center justify-between">
                  <div class="flex items-center gap-2">
                    <Terminal class="w-4 h-4 text-surface-400" />
                    <span class="text-sm font-medium text-surface-200">
                      {{ settingsStore.cliStatus.cli_name || 'Claude CLI' }}
                    </span>
                  </div>
                  <span
                    class="text-xs font-medium"
                    :class="{
                      'text-success-500': settingsStore.cliReady,
                      'text-warning-500': settingsStore.cliStatus.installed && !settingsStore.cliStatus.authenticated,
                      'text-error-500': !settingsStore.cliStatus.installed,
                    }"
                  >
                    <template v-if="settingsStore.cliReady">Authenticated</template>
                    <template v-else-if="settingsStore.cliStatus.installed">Not Authenticated</template>
                    <template v-else>Not Found</template>
                  </span>
                </div>
                <div class="text-xs text-surface-500 font-mono mt-1 ml-6 truncate" v-if="settingsStore.cliStatus.installed" :title="settingsStore.cliStatus.path ?? ''">
                  {{ settingsStore.cliStatus.path }}<template v-if="settingsStore.cliStatus.version"> &middot; v{{ settingsStore.cliStatus.version }}</template>
                </div>
                <div v-else class="text-xs text-surface-500 mt-1 ml-6">
                  Install: <code class="px-1 bg-surface-700 rounded text-surface-400">npm install -g @anthropic-ai/claude-code</code>
                </div>
              </div>
            </div>
          </div>
        </section>

        <!-- Model Selection -->
        <section class="bg-surface-900 border border-surface-800 rounded-lg p-5">
          <h3 class="text-sm font-medium text-surface-200 mb-3">Model</h3>
          <div class="space-y-2">
            <label
              v-for="m in settingsStore.availableModels"
              :key="m.id"
              class="flex items-center gap-3 p-3 rounded-lg border cursor-pointer transition-colors"
              :class="settingsStore.model === m.id ? 'border-accent-500 bg-accent-500/5' : 'border-surface-700 hover:border-surface-600'"
            >
              <input
                type="radio"
                :value="m.id"
                v-model="settingsStore.model"
                class="accent-accent-500"
              />
              <div>
                <div class="text-sm font-medium">{{ m.name }}</div>
                <div class="text-xs text-surface-500">{{ m.description }}</div>
              </div>
            </label>
          </div>
        </section>

        <!-- Permission Mode -->
        <section class="bg-surface-900 border border-surface-800 rounded-lg p-5">
          <h3 class="text-sm font-medium text-surface-200 mb-3">Permission Mode</h3>
          <div class="space-y-2">
            <label
              v-for="pm in permissionModes"
              :key="pm.value"
              class="flex items-center gap-3 p-3 rounded-lg border cursor-pointer transition-colors"
              :class="settingsStore.permissionMode === pm.value ? 'border-accent-500 bg-accent-500/5' : 'border-surface-700 hover:border-surface-600'"
            >
              <input
                type="radio"
                :value="pm.value"
                v-model="settingsStore.permissionMode"
                class="accent-accent-500"
              />
              <div>
                <div class="text-sm font-medium">{{ pm.label }}</div>
                <div class="text-xs text-surface-500">{{ pm.desc }}</div>
              </div>
            </label>
          </div>
        </section>

        <!-- Budget -->
        <section class="bg-surface-900 border border-surface-800 rounded-lg p-5">
          <h3 class="text-sm font-medium text-surface-200 mb-3">Max Budget (USD)</h3>
          <input
            type="number"
            v-model.number="settingsStore.maxBudgetUsd"
            step="0.5"
            min="0"
            class="w-full bg-surface-800 border border-surface-700 rounded-lg px-3 py-2 text-sm text-surface-100 focus:outline-none focus:border-accent-500"
          />
        </section>

        <!-- Terminal -->
        <section class="bg-surface-900 border border-surface-800 rounded-lg p-5">
          <div class="flex items-center justify-between">
            <div>
              <h3 class="text-sm font-medium text-surface-200">Open Terminal on New Session</h3>
              <p class="text-xs text-surface-500 mt-1">Automatically open a macOS Terminal window that streams the conversation when a session starts.</p>
            </div>
            <button
              @click="settingsStore.openTerminalOnSession = !settingsStore.openTerminalOnSession"
              class="relative inline-flex h-6 w-11 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none"
              :class="settingsStore.openTerminalOnSession ? 'bg-accent-500' : 'bg-surface-700'"
            >
              <span
                class="pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out"
                :class="settingsStore.openTerminalOnSession ? 'translate-x-5' : 'translate-x-0'"
              />
            </button>
          </div>
        </section>

        <!-- System Prompt -->
        <section class="bg-surface-900 border border-surface-800 rounded-lg p-5">
          <h3 class="text-sm font-medium text-surface-200 mb-3">Custom System Prompt</h3>
          <textarea
            v-model="settingsStore.systemPrompt"
            rows="4"
            class="w-full bg-surface-800 border border-surface-700 rounded-lg px-3 py-2 text-sm text-surface-100 focus:outline-none focus:border-accent-500 resize-none font-mono"
            placeholder="Additional instructions for Claude..."
          />
        </section>

        <!-- Allowed Tools -->
        <section class="bg-surface-900 border border-surface-800 rounded-lg p-5">
          <h3 class="text-sm font-medium text-surface-200 mb-3">Allowed Tools</h3>
          <p class="text-xs text-surface-500 mb-3">Leave all unchecked to allow all tools.</p>
          <div class="grid grid-cols-2 gap-2">
            <label
              v-for="tool in settingsStore.availableTools"
              :key="tool.name"
              class="flex items-center gap-2 p-2 rounded bg-surface-800 cursor-pointer text-sm"
            >
              <input
                type="checkbox"
                :value="tool.name"
                v-model="settingsStore.allowedTools"
                class="accent-accent-500"
              />
              <span class="text-surface-300">{{ tool.name }}</span>
            </label>
          </div>
        </section>
      </div>
    </div>
  </div>
</template>
