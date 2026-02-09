import { api } from './api'

export interface CodeServerStatus {
  installed: boolean
  running: boolean
  port: number | null
  projectDir: string | null
  path: string | null
  version: string | null
}

export const codeServerService = {
  status: () =>
    api.get<CodeServerStatus>('/code-server/status'),

  start: (projectDir: string) =>
    api.post<{ status: string; port: number; projectDir: string }>(
      '/code-server/start',
      { project_dir: projectDir }
    ),

  stop: () =>
    api.post<{ status: string }>('/code-server/stop'),

  restart: (projectDir: string) =>
    api.post<{ status: string; port: number; projectDir: string }>(
      '/code-server/restart',
      { project_dir: projectDir }
    ),
}
