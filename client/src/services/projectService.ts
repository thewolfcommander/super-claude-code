import { api } from './api'

export const projectService = {
  browse: (path: string, depth = 2) =>
    api.post<{ tree: any[] }>('/projects/browse', { path, depth }),

  readFile: (filePath: string, offset?: number, limit?: number) =>
    api.post<{ content: string; totalLines: number; offset: number }>(
      '/projects/read-file',
      { file_path: filePath, offset, limit }
    ),

  writeFile: (filePath: string, content: string) =>
    api.post<{ status: string; bytesWritten: number }>(
      '/projects/write-file',
      { file_path: filePath, content }
    ),

  validateDirectory: (path: string) =>
    api.post<{ valid: boolean; has_git: boolean; has_claude: boolean; has_package_json: boolean }>(
      '/projects/validate-directory',
      { path }
    ),

  recentDirectories: () =>
    api.get<{ directories: string[] }>('/projects/directories'),

  listDirs: (path: string) =>
    api.post<{
      path: string
      parent: string
      dirs: { name: string; path: string; has_git: boolean; has_claude: boolean; has_package_json: boolean }[]
    }>('/projects/list-dirs', { path }),
}
