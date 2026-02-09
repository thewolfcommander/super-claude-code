<script setup lang="ts">
import { ref } from 'vue'
import { Rocket, Terminal, RefreshCw } from 'lucide-vue-next'
import { useProjectStore } from '@/stores/project'
import { api } from '@/services/api'
import BaseButton from '@/components/common/BaseButton.vue'

const projectStore = useProjectStore()
const deployCommand = ref('npm run deploy')
const deployId = ref<string | null>(null)
const deployStatus = ref<string>('')
const deployLogs = ref<string[]>([])
const isDeploying = ref(false)
const pollTimer = ref<ReturnType<typeof setInterval> | null>(null)

async function triggerDeploy() {
  if (!projectStore.projectDir) return
  isDeploying.value = true
  deployLogs.value = []

  try {
    const res = await api.post<{ deployId: string; status: string }>('/deploy/trigger', {
      project_dir: projectStore.projectDir,
      command: deployCommand.value,
    })
    deployId.value = res.deployId
    deployStatus.value = 'running'
    startPolling()
  } catch (e: any) {
    deployStatus.value = 'failed'
    deployLogs.value = [e.message || 'Failed to trigger deploy']
    isDeploying.value = false
  }
}

function startPolling() {
  pollTimer.value = setInterval(async () => {
    if (!deployId.value) return
    try {
      const res = await api.get<{ status: string; logs: string[] }>(`/deploy/${deployId.value}/status`)
      deployLogs.value = res.logs
      deployStatus.value = res.status

      if (res.status !== 'running') {
        stopPolling()
        isDeploying.value = false
      }
    } catch {
      stopPolling()
      isDeploying.value = false
    }
  }, 2000)
}

function stopPolling() {
  if (pollTimer.value) {
    clearInterval(pollTimer.value)
    pollTimer.value = null
  }
}
</script>

<template>
  <div class="h-full overflow-y-auto p-6">
    <div class="max-w-3xl mx-auto">
      <div class="flex items-center justify-between mb-6">
        <h2 class="text-xl font-semibold">Deploy</h2>
      </div>

      <div v-if="!projectStore.projectDir" class="text-center py-12 text-surface-500">
        Set a project directory first
      </div>

      <template v-else>
        <!-- Deploy config -->
        <section class="bg-surface-900 border border-surface-800 rounded-lg p-5 mb-4">
          <h3 class="text-sm font-medium text-surface-200 mb-3">Deploy Command</h3>
          <div class="flex gap-3">
            <input
              v-model="deployCommand"
              type="text"
              class="flex-1 bg-surface-800 border border-surface-700 rounded-lg px-3 py-2 text-sm text-surface-100 font-mono focus:outline-none focus:border-accent-500"
            />
            <BaseButton :loading="isDeploying" @click="triggerDeploy">
              <Rocket class="w-4 h-4" />
              Deploy
            </BaseButton>
          </div>
        </section>

        <!-- Deploy status -->
        <section v-if="deployId" class="bg-surface-900 border border-surface-800 rounded-lg p-5">
          <div class="flex items-center gap-2 mb-3">
            <Terminal class="w-4 h-4 text-surface-400" />
            <h3 class="text-sm font-medium text-surface-200">Output</h3>
            <span
              class="ml-auto px-2 py-0.5 rounded text-xs font-medium"
              :class="{
                'bg-yellow-500/20 text-yellow-400': deployStatus === 'running',
                'bg-green-500/20 text-green-400': deployStatus === 'success',
                'bg-red-500/20 text-red-400': deployStatus === 'failed',
              }"
            >
              {{ deployStatus }}
            </span>
          </div>
          <div class="bg-surface-950 rounded-lg p-3 max-h-80 overflow-y-auto font-mono text-xs text-surface-400">
            <div v-for="(line, i) in deployLogs" :key="i" class="py-0.5">{{ line }}</div>
            <div v-if="deployLogs.length === 0 && isDeploying" class="text-surface-500 animate-pulse">
              Waiting for output...
            </div>
          </div>
        </section>
      </template>
    </div>
  </div>
</template>
