import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { SkillInfo, SkillCreatePayload, SkillUpdatePayload } from '@/types/skill'
import { skillService } from '@/services/skillService'

export const useSkillStore = defineStore('skill', () => {
  const skills = ref<SkillInfo[]>([])
  const selectedSkill = ref<SkillInfo | null>(null)
  const isLoading = ref(false)
  const error = ref<string | null>(null)

  async function fetchSkills(projectDir?: string, scope?: string) {
    isLoading.value = true
    error.value = null
    try {
      const res = await skillService.list(projectDir, scope)
      skills.value = res.skills
    } catch (e: any) {
      error.value = e.message || 'Failed to fetch skills'
      console.error('Failed to fetch skills:', e)
    } finally {
      isLoading.value = false
    }
  }

  async function fetchSkillDetail(path: string) {
    try {
      selectedSkill.value = await skillService.detail(path)
    } catch (e: any) {
      console.error('Failed to fetch skill detail:', e)
    }
  }

  async function createSkill(data: SkillCreatePayload) {
    const res = await skillService.create(data)
    return res.path
  }

  async function updateSkill(data: SkillUpdatePayload) {
    await skillService.update(data)
  }

  async function deleteSkill(path: string) {
    await skillService.delete(path)
    skills.value = skills.value.filter(s => s.path !== path)
  }

  function clearSelection() {
    selectedSkill.value = null
  }

  return {
    skills,
    selectedSkill,
    isLoading,
    error,
    fetchSkills,
    fetchSkillDetail,
    createSkill,
    updateSkill,
    deleteSkill,
    clearSelection,
  }
})
