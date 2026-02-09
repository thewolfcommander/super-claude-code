export interface PluginAuthor {
  name: string
  email?: string
}

export interface PluginMetadata {
  name: string
  description: string
  version?: string
  author?: PluginAuthor
}

export interface InstalledPlugin {
  name: string
  marketplace: string
  full_id: string
  scope: string
  install_path: string
  version: string
  installed_at: string
  last_updated: string
  git_commit_sha?: string
  metadata?: PluginMetadata
  has_agents: boolean
  has_skills: boolean
  has_commands: boolean
  has_mcp: boolean
  enabled: boolean
}

export interface MarketplacePlugin {
  name: string
  marketplace: string
  description: string
  author?: PluginAuthor
  version?: string
  is_external: boolean
  is_installed: boolean
  has_agents: boolean
  has_skills: boolean
  has_commands: boolean
  has_mcp: boolean
}

export interface MarketplaceInfo {
  name: string
  source: string
  repo: string
  install_location: string
  last_updated?: string
}

export interface PluginDetail {
  name: string
  install_path: string
  metadata?: PluginMetadata
  skills: string[]
  agents: string[]
  commands: string[]
  has_mcp: boolean
  has_agents: boolean
  has_skills: boolean
  has_commands: boolean
}
