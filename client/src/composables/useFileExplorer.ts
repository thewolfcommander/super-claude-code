import { ref } from 'vue'
import { projectService } from '@/services/projectService'

export interface FileNode {
  name: string
  path: string
  is_dir: boolean
  size: number
  children?: FileNode[]
}

export function useFileExplorer() {
  const tree = ref<FileNode[]>([])
  const currentFile = ref<{ path: string; content: string; totalLines: number } | null>(null)
  const isLoading = ref(false)
  const error = ref<string | null>(null)

  async function browse(path: string, depth = 2) {
    isLoading.value = true
    error.value = null
    try {
      const res = await projectService.browse(path, depth)
      tree.value = res.tree
    } catch (e: any) {
      error.value = e.message || 'Failed to browse directory'
    } finally {
      isLoading.value = false
    }
  }

  async function readFile(filePath: string) {
    isLoading.value = true
    error.value = null
    try {
      const res = await projectService.readFile(filePath)
      currentFile.value = { path: filePath, content: res.content, totalLines: res.totalLines }
    } catch (e: any) {
      error.value = e.message || 'Failed to read file'
    } finally {
      isLoading.value = false
    }
  }

  async function writeFile(filePath: string, content: string) {
    isLoading.value = true
    error.value = null
    try {
      await projectService.writeFile(filePath, content)
    } catch (e: any) {
      error.value = e.message || 'Failed to write file'
    } finally {
      isLoading.value = false
    }
  }

  return {
    tree,
    currentFile,
    isLoading,
    error,
    browse,
    readFile,
    writeFile,
  }
}
