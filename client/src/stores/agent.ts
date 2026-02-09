import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { AgentInfo, AgentCreatePayload, AgentUpdatePayload } from '@/types/agent'
import { agentService } from '@/services/agentService'

export const useAgentStore = defineStore('agent', () => {
  const agents = ref<AgentInfo[]>([])
  const selectedAgent = ref<AgentInfo | null>(null)
  const isLoading = ref(false)
  const error = ref<string | null>(null)

  async function fetchAgents(projectDir?: string, scope?: string) {
    isLoading.value = true
    error.value = null
    try {
      const res = await agentService.list(projectDir, scope)
      agents.value = res.agents
    } catch (e: any) {
      error.value = e.message || 'Failed to fetch agents'
      console.error('Failed to fetch agents:', e)
    } finally {
      isLoading.value = false
    }
  }

  async function fetchAgentDetail(path: string) {
    try {
      selectedAgent.value = await agentService.detail(path)
    } catch (e: any) {
      console.error('Failed to fetch agent detail:', e)
    }
  }

  async function createAgent(data: AgentCreatePayload) {
    const res = await agentService.create(data)
    return res.path
  }

  async function updateAgent(data: AgentUpdatePayload) {
    await agentService.update(data)
  }

  async function deleteAgent(path: string) {
    await agentService.delete(path)
    agents.value = agents.value.filter(a => a.path !== path)
  }

  function clearSelection() {
    selectedAgent.value = null
  }

  return {
    agents,
    selectedAgent,
    isLoading,
    error,
    fetchAgents,
    fetchAgentDetail,
    createAgent,
    updateAgent,
    deleteAgent,
    clearSelection,
  }
})
