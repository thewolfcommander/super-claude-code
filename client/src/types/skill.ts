export interface SkillFrontmatter {
  name: string
  description: string
  user_invocable?: boolean
  disable_model_invocation?: boolean
  context?: string
  allowed_tools?: string[]
  model?: string
  version?: string
}

export interface SkillInfo {
  name: string
  scope: 'personal' | 'project' | 'plugin'
  path: string
  frontmatter: SkillFrontmatter
  content: string
  plugin_name?: string
}

export interface SkillCreatePayload {
  name: string
  scope: 'personal' | 'project'
  project_dir?: string
  frontmatter: SkillFrontmatter
  content: string
}

export interface SkillUpdatePayload {
  path: string
  frontmatter: SkillFrontmatter
  content: string
}
