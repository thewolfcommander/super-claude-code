export interface ModelInfo {
  id: string
  name: string
  description: string
}

export interface ToolInfo {
  name: string
  description: string
}

export type PermissionMode = 'default' | 'plan' | 'acceptEdits' | 'bypassPermissions'

export interface McpServerConfig {
  type: 'stdio' | 'sse' | 'http'
  command?: string
  args?: string[]
  url?: string
  env?: Record<string, string>
}

export interface CliStatus {
  installed: boolean
  path: string | null
  version: string | null
  cli_name: string | null
  authenticated: boolean
  account: string | null
}

export interface DashboardConfig {
  model: string
  permissionMode: PermissionMode
  maxBudgetUsd: number
  allowedTools: string[]
  systemPrompt: string
  mcpServers: Record<string, McpServerConfig>
}
