import { ref, computed } from 'vue'
import { codeServerService, type CodeServerStatus } from '@/services/codeServerService'
import { useProjectStore } from '@/stores/project'
import { useSettingsStore } from '@/stores/settings'

export function useCodeServer() {
  const projectStore = useProjectStore()
  const settingsStore = useSettingsStore()

  const status = ref<CodeServerStatus>({
    installed: false,
    running: false,
    port: null,
    projectDir: null,
    path: null,
    version: null,
  })
  const isLoading = ref(false)
  const error = ref<string | null>(null)

  const iframeUrl = computed(() => {
    if (!status.value.running || !status.value.port) return null
    return `http://localhost:${status.value.port}`
  })

  const canStart = computed(() =>
    status.value.installed &&
    !status.value.running &&
    !isLoading.value &&
    !!projectStore.projectDir
  )

  const needsRestart = computed(() =>
    status.value.running &&
    status.value.projectDir !== projectStore.projectDir &&
    !!projectStore.projectDir
  )

  async function fetchStatus() {
    try {
      status.value = await codeServerService.status()
    } catch (e: any) {
      error.value = e.message || 'Failed to fetch code-server status'
    }
  }

  async function start() {
    if (!projectStore.projectDir) return
    isLoading.value = true
    error.value = null
    try {
      const res = await codeServerService.start(projectStore.projectDir)
      status.value = {
        ...status.value,
        running: true,
        port: res.port,
        projectDir: res.projectDir,
      }
    } catch (e: any) {
      error.value = e.message || 'Failed to start code-server'
    } finally {
      isLoading.value = false
    }
  }

  async function stop() {
    isLoading.value = true
    error.value = null
    try {
      await codeServerService.stop()
      status.value = {
        ...status.value,
        running: false,
        port: null,
        projectDir: null,
      }
    } catch (e: any) {
      error.value = e.message || 'Failed to stop code-server'
    } finally {
      isLoading.value = false
    }
  }

  async function restart() {
    if (!projectStore.projectDir) return
    isLoading.value = true
    error.value = null
    try {
      const res = await codeServerService.restart(projectStore.projectDir)
      status.value = {
        ...status.value,
        running: true,
        port: res.port,
        projectDir: res.projectDir,
      }
    } catch (e: any) {
      error.value = e.message || 'Failed to restart code-server'
    } finally {
      isLoading.value = false
    }
  }

  async function ensureRunning() {
    await fetchStatus()
    if (canStart.value) {
      await start()
    }
  }

  return {
    status,
    isLoading,
    error,
    iframeUrl,
    canStart,
    needsRestart,
    fetchStatus,
    ensureRunning,
    start,
    stop,
    restart,
  }
}
