export interface AgentFrontmatter {
  name: string
  description: string
  model?: string
  tools?: string[]
  disallowed_tools?: string[]
  permission_mode?: string
  max_turns?: number
  context?: string
  color?: string
}

export interface AgentInfo {
  name: string
  scope: 'personal' | 'project' | 'plugin'
  path: string
  frontmatter: AgentFrontmatter
  content: string
  plugin_name?: string
}

export interface AgentCreatePayload {
  name: string
  scope: 'personal' | 'project'
  project_dir?: string
  frontmatter: AgentFrontmatter
  content: string
}

export interface AgentUpdatePayload {
  path: string
  frontmatter: AgentFrontmatter
  content: string
}
