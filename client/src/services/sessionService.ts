import { api } from './api'
import type { SessionInfo, SessionCreate } from '@/types/session'

export const sessionService = {
  list: (limit = 50, offset = 0) =>
    api.get<{ sessions: SessionInfo[]; total: number }>(
      `/sessions?limit=${limit}&offset=${offset}`
    ),

  get: (sessionId: string) =>
    api.get<SessionInfo>(`/sessions/${sessionId}`),

  create: (data: SessionCreate) =>
    api.post<{ sessionId: string; status: string }>('/sessions', data),

  delete: (sessionId: string) =>
    api.delete<{ status: string }>(`/sessions/${sessionId}`),

  fork: (sessionId: string, prompt?: string) =>
    api.post<{ newSessionId: string; status: string }>(
      `/sessions/${sessionId}/fork`,
      { prompt }
    ),
}
