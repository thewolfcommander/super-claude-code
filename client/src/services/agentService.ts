import { api } from './api'
import type { AgentInfo, AgentCreatePayload, AgentUpdatePayload } from '@/types/agent'

export const agentService = {
  list: (projectDir?: string, scope?: string) => {
    const params = new URLSearchParams()
    if (projectDir) params.set('project_dir', projectDir)
    if (scope) params.set('scope', scope)
    const qs = params.toString()
    return api.get<{ agents: AgentInfo[] }>(`/agents${qs ? `?${qs}` : ''}`)
  },

  detail: (path: string) =>
    api.get<AgentInfo>(`/agents/detail?path=${encodeURIComponent(path)}`),

  create: (data: AgentCreatePayload) =>
    api.post<{ status: string; path: string }>('/agents', data),

  update: (data: AgentUpdatePayload) =>
    api.put<{ status: string }>('/agents', data),

  delete: (path: string) =>
    api.delete<{ status: string }>(`/agents?path=${encodeURIComponent(path)}`),
}
