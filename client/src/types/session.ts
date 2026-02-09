export interface SessionInfo {
  session_id: string
  project_dir: string
  model: string
  permission_mode: string
  created_at: string
  updated_at: string
  total_cost_usd: number
  total_turns: number
  display_name: string
  is_active: boolean
}

export interface SessionCreate {
  project_dir: string
  model?: string
  permission_mode?: string
  display_name?: string
}
