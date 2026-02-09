import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { PermissionMode, McpServerConfig, ModelInfo, ToolInfo, CliStatus } from '@/types/settings'
import { api } from '@/services/api'

const CLI_STATUS_URL = '/cli/status'
const CLI_REFRESH_URL = '/cli/refresh'

export const useSettingsStore = defineStore('settings', () => {
  const model = ref('claude-sonnet-4-5-20250929')
  const permissionMode = ref<PermissionMode>('acceptEdits')
  const maxBudgetUsd = ref(5.0)
  const systemPrompt = ref('')
  const allowedTools = ref<string[]>([])
  const mcpServers = ref<Record<string, McpServerConfig>>({})
  const projectDir = ref('')
  const openTerminalOnSession = ref(true)

  const availableModels = ref<ModelInfo[]>([])
  const availableTools = ref<ToolInfo[]>([])

  // Claude CLI status
  const cliStatus = ref<CliStatus>({
    installed: false,
    path: null,
    version: null,
    cli_name: null,
    authenticated: false,
    account: null,
  })

  const serverReachable = ref(false)

  const cliReady = computed(() => cliStatus.value.installed && cliStatus.value.authenticated)

  async function fetchCliStatus() {
    try {
      cliStatus.value = await api.get<CliStatus>(CLI_STATUS_URL)
      serverReachable.value = true
    } catch {
      serverReachable.value = false
    }
  }

  async function refreshCliStatus() {
    try {
      cliStatus.value = await api.post<CliStatus>(CLI_REFRESH_URL)
      serverReachable.value = true
    } catch {
      serverReachable.value = false
    }
  }

  async function fetchConfig() {
    try {
      const config = await api.get<any>('/config')
      model.value = config.model
      permissionMode.value = config.permission_mode
      maxBudgetUsd.value = config.max_budget_usd
      systemPrompt.value = config.system_prompt
      allowedTools.value = config.allowed_tools
      mcpServers.value = config.mcp_servers
      if (config.open_terminal_on_session !== undefined) openTerminalOnSession.value = config.open_terminal_on_session
    } catch {
      // Use defaults
    }
  }

  async function saveConfig() {
    await api.put('/config', {
      model: model.value,
      permission_mode: permissionMode.value,
      max_budget_usd: maxBudgetUsd.value,
      system_prompt: systemPrompt.value,
      allowed_tools: allowedTools.value,
      mcp_servers: mcpServers.value,
      open_terminal_on_session: openTerminalOnSession.value,
    })
  }

  async function fetchModels() {
    try {
      const res = await api.get<{ models: ModelInfo[] }>('/config/models')
      availableModels.value = res.models
    } catch {
      // Use defaults
    }
  }

  async function fetchTools() {
    try {
      const res = await api.get<{ tools: ToolInfo[] }>('/config/tools')
      availableTools.value = res.tools
    } catch {
      // Use defaults
    }
  }

  function loadFromStorage() {
    const stored = localStorage.getItem('claude-dashboard-settings')
    if (stored) {
      try {
        const parsed = JSON.parse(stored)
        if (parsed.model) model.value = parsed.model
        if (parsed.permissionMode) permissionMode.value = parsed.permissionMode
        if (parsed.maxBudgetUsd) maxBudgetUsd.value = parsed.maxBudgetUsd
        if (parsed.projectDir) projectDir.value = parsed.projectDir
        if (parsed.openTerminalOnSession !== undefined) openTerminalOnSession.value = parsed.openTerminalOnSession
      } catch {
        // ignore
      }
    }
  }

  function saveToStorage() {
    localStorage.setItem('claude-dashboard-settings', JSON.stringify({
      model: model.value,
      permissionMode: permissionMode.value,
      maxBudgetUsd: maxBudgetUsd.value,
      projectDir: projectDir.value,
      openTerminalOnSession: openTerminalOnSession.value,
    }))
  }

  return {
    model,
    permissionMode,
    maxBudgetUsd,
    systemPrompt,
    allowedTools,
    mcpServers,
    projectDir,
    openTerminalOnSession,
    availableModels,
    availableTools,
    cliStatus,
    cliReady,
    serverReachable,
    fetchCliStatus,
    refreshCliStatus,
    fetchConfig,
    saveConfig,
    fetchModels,
    fetchTools,
    loadFromStorage,
    saveToStorage,
  }
})
