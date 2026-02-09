import { defineStore } from 'pinia'
import { ref } from 'vue'
import { projectService } from '@/services/projectService'

export const useProjectStore = defineStore('project', () => {
  const projectDir = ref('')
  const recentDirs = ref<string[]>([])
  const isValid = ref(false)
  const hasGit = ref(false)

  async function setProjectDir(dir: string) {
    projectDir.value = dir
    try {
      const res = await projectService.validateDirectory(dir)
      isValid.value = res.valid
      hasGit.value = res.has_git
    } catch {
      isValid.value = false
      hasGit.value = false
    }
    // Persist to localStorage
    localStorage.setItem('claude-dashboard-project-dir', dir)
  }

  async function fetchRecentDirs() {
    try {
      const res = await projectService.recentDirectories()
      recentDirs.value = res.directories
    } catch {
      // ignore
    }
  }

  function loadFromStorage() {
    const stored = localStorage.getItem('claude-dashboard-project-dir')
    if (stored) {
      projectDir.value = stored
    }
  }

  return {
    projectDir,
    recentDirs,
    isValid,
    hasGit,
    setProjectDir,
    fetchRecentDirs,
    loadFromStorage,
  }
})
