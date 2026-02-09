import { api } from './api'
import type { SkillInfo, SkillCreatePayload, SkillUpdatePayload } from '@/types/skill'

export const skillService = {
  list: (projectDir?: string, scope?: string) => {
    const params = new URLSearchParams()
    if (projectDir) params.set('project_dir', projectDir)
    if (scope) params.set('scope', scope)
    const qs = params.toString()
    return api.get<{ skills: SkillInfo[] }>(`/skills${qs ? `?${qs}` : ''}`)
  },

  detail: (path: string) =>
    api.get<SkillInfo>(`/skills/detail?path=${encodeURIComponent(path)}`),

  create: (data: SkillCreatePayload) =>
    api.post<{ status: string; path: string }>('/skills', data),

  update: (data: SkillUpdatePayload) =>
    api.put<{ status: string }>('/skills', data),

  delete: (path: string) =>
    api.delete<{ status: string }>(`/skills?path=${encodeURIComponent(path)}`),
}
