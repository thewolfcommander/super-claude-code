import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { SlashCommand } from '@/types/command'
import { api } from '@/services/api'

export const useCommandsStore = defineStore('commands', () => {
  const commands = ref<SlashCommand[]>([])
  const loaded = ref(false)

  const toolCommands = computed(() => commands.value.filter(c => c.category === 'tools'))
  const workflowCommands = computed(() => commands.value.filter(c => c.category === 'workflows'))

  async function fetchCommands() {
    if (loaded.value) return
    try {
      const res = await api.get<{ commands: SlashCommand[] }>('/commands')
      commands.value = res.commands
      loaded.value = true
    } catch {
      // silently fail
    }
  }

  function search(query: string): SlashCommand[] {
    if (!query) return commands.value
    const q = query.toLowerCase()
    return commands.value.filter(
      c => c.name.includes(q) || c.description.toLowerCase().includes(q) || c.subcategory.includes(q),
    )
  }

  function getByName(name: string): SlashCommand | undefined {
    return commands.value.find(c => c.name === name)
  }

  function resolvePrompt(command: SlashCommand, args: string): string {
    if (command.hasArguments && args.trim()) {
      return command.promptTemplate.replace('$ARGUMENTS', args.trim())
    }
    // If no arguments needed or none provided, strip the placeholder
    return command.promptTemplate.replace('$ARGUMENTS', '').replace(/\n\n\n+/g, '\n\n').trim()
  }

  return {
    commands,
    loaded,
    toolCommands,
    workflowCommands,
    fetchCommands,
    search,
    getByName,
    resolvePrompt,
  }
})
