import { api } from './api'

export const gitService = {
  status: (projectDir: string) =>
    api.get<any>(`/git/status?project_dir=${encodeURIComponent(projectDir)}`),

  commit: (projectDir: string, message: string, files?: string[]) =>
    api.post<{ commit_hash: string; status: string }>('/git/commit', {
      message,
      files,
      project_dir: projectDir,
    }),

  branches: (projectDir: string) =>
    api.get<{ branches: any[]; current: string }>(
      `/git/branches?project_dir=${encodeURIComponent(projectDir)}`
    ),

  checkout: (projectDir: string, branch: string, create = false) =>
    api.post<{ status: string; branch: string }>('/git/checkout', {
      branch,
      project_dir: projectDir,
      create,
    }),

  diff: (projectDir: string, staged = false) =>
    api.get<{ diff: string }>(
      `/git/diff?project_dir=${encodeURIComponent(projectDir)}&staged=${staged}`
    ),

  log: (projectDir: string, limit = 20) =>
    api.get<{ commits: any[] }>(
      `/git/log?project_dir=${encodeURIComponent(projectDir)}&limit=${limit}`
    ),

  createPR: (projectDir: string, title: string, body: string, base?: string, head?: string) =>
    api.post<{ prUrl: string; status: string }>('/git/create-pr', {
      title,
      body,
      base,
      head,
      project_dir: projectDir,
    }),
}
