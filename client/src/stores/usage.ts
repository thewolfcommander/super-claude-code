import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useUsageStore = defineStore('usage', () => {
  const totalCostUsd = ref(0)
  const totalInputTokens = ref(0)
  const totalOutputTokens = ref(0)
  const sessionCosts = ref<{ sessionId: string; cost: number; timestamp: string }[]>([])

  const formattedCost = computed(() => `$${totalCostUsd.value.toFixed(4)}`)
  const totalTokens = computed(() => totalInputTokens.value + totalOutputTokens.value)

  function addUsage(cost: number, inputTokens: number, outputTokens: number, sessionId?: string) {
    totalCostUsd.value += cost
    totalInputTokens.value += inputTokens
    totalOutputTokens.value += outputTokens
    if (sessionId) {
      sessionCosts.value.push({
        sessionId,
        cost,
        timestamp: new Date().toISOString(),
      })
    }
  }

  function reset() {
    totalCostUsd.value = 0
    totalInputTokens.value = 0
    totalOutputTokens.value = 0
    sessionCosts.value = []
  }

  return {
    totalCostUsd,
    totalInputTokens,
    totalOutputTokens,
    sessionCosts,
    formattedCost,
    totalTokens,
    addUsage,
    reset,
  }
})
