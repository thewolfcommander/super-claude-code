<script setup lang="ts">
import { onMounted } from 'vue'
import { Save } from 'lucide-vue-next'
import { useSettingsStore } from '@/stores/settings'
import BaseButton from '@/components/common/BaseButton.vue'
import type { PermissionMode } from '@/types/settings'

const settingsStore = useSettingsStore()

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
