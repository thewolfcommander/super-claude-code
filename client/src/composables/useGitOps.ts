import { ref } from 'vue'
import { gitService } from '@/services/gitService'

export function useGitOps() {
  const status = ref<any>(null)
  const branches = ref<any[]>([])
  const commits = ref<any[]>([])
  const diff = ref('')
  const isLoading = ref(false)
  const error = ref<string | null>(null)

  async function fetchStatus(projectDir: string) {
    isLoading.value = true
    try {
      status.value = await gitService.status(projectDir)
    } catch (e: any) {
      error.value = e.message
    } finally {
      isLoading.value = false
    }
  }

  async function fetchBranches(projectDir: string) {
    try {
      const res = await gitService.branches(projectDir)
      branches.value = res.branches
    } catch (e: any) {
      error.value = e.message
    }
  }

  async function fetchCommits(projectDir: string, limit = 20) {
    try {
      const res = await gitService.log(projectDir, limit)
      commits.value = res.commits
    } catch (e: any) {
      error.value = e.message
    }
  }

  async function fetchDiff(projectDir: string, staged = false) {
    try {
      const res = await gitService.diff(projectDir, staged)
      diff.value = res.diff
    } catch (e: any) {
      error.value = e.message
    }
  }

  async function commit(projectDir: string, message: string, files?: string[]) {
    isLoading.value = true
    try {
      return await gitService.commit(projectDir, message, files)
    } catch (e: any) {
      error.value = e.message
      throw e
    } finally {
      isLoading.value = false
    }
  }

  async function checkout(projectDir: string, branch: string, create = false) {
    isLoading.value = true
    try {
      return await gitService.checkout(projectDir, branch, create)
    } catch (e: any) {
      error.value = e.message
      throw e
    } finally {
      isLoading.value = false
    }
  }

  return {
    status,
    branches,
    commits,
    diff,
    isLoading,
    error,
    fetchStatus,
    fetchBranches,
    fetchCommits,
    fetchDiff,
    commit,
    checkout,
  }
}
