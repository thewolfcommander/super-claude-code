<script setup lang="ts">
import { onMounted, ref, computed } from 'vue'
import { Plus, Bot, Pencil, Trash2, Eye } from 'lucide-vue-next'
import { useAgentStore } from '@/stores/agent'
import { useSettingsStore } from '@/stores/settings'
import type { AgentInfo, AgentFrontmatter } from '@/types/agent'
import BaseButton from '@/components/common/BaseButton.vue'
import BaseModal from '@/components/common/BaseModal.vue'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'
import MarkdownRenderer from '@/components/common/MarkdownRenderer.vue'

const agentStore = useAgentStore()
const settingsStore = useSettingsStore()

const scopeFilter = ref<string>('all')
const showFormModal = ref(false)
const showDetailModal = ref(false)
const editingAgent = ref<AgentInfo | null>(null)

// Form state
const formName = ref('')
const formScope = ref<'personal' | 'project'>('personal')
const formDescription = ref('')
const formContent = ref('')
const formModel = ref('')
const formPermissionMode = ref('')
const formMaxTurns = ref<number | undefined>(undefined)
const formContext = ref('')
const formTools = ref('')
const formDisallowedTools = ref('')

const filteredAgents = computed(() => {
  if (scopeFilter.value === 'all') return agentStore.agents
  return agentStore.agents.filter(a => a.scope === scopeFilter.value)
})

const scopeTabs = [
  { value: 'all', label: 'All' },
  { value: 'personal', label: 'Personal' },
  { value: 'project', label: 'Project' },
  { value: 'plugin', label: 'Plugin' },
]

const modelOptions = [
  { value: '', label: 'Inherit' },
  { value: 'opus', label: 'Opus' },
  { value: 'sonnet', label: 'Sonnet' },
  { value: 'haiku', label: 'Haiku' },
]

const permissionModes = [
  { value: '', label: 'Default' },
  { value: 'default', label: 'Ask for approval' },
  { value: 'plan', label: 'Plan mode' },
  { value: 'acceptEdits', label: 'Accept edits' },
  { value: 'delegate', label: 'Delegate' },
  { value: 'bypassPermissions', label: 'Bypass all' },
]

onMounted(() => {
  agentStore.fetchAgents(settingsStore.projectDir || undefined)
})

function openCreate() {
  editingAgent.value = null
  formName.value = ''
  formScope.value = 'personal'
  formDescription.value = ''
  formContent.value = ''
  formModel.value = ''
  formPermissionMode.value = ''
  formMaxTurns.value = undefined
  formContext.value = ''
  formTools.value = ''
  formDisallowedTools.value = ''
  showFormModal.value = true
}

function openEdit(agent: AgentInfo) {
  editingAgent.value = agent
  formName.value = agent.frontmatter.name || agent.name
  formScope.value = agent.scope === 'plugin' ? 'personal' : (agent.scope as 'personal' | 'project')
  formDescription.value = agent.frontmatter.description || ''
  formContent.value = agent.content
  formModel.value = agent.frontmatter.model || ''
  formPermissionMode.value = agent.frontmatter.permission_mode || ''
  formMaxTurns.value = agent.frontmatter.max_turns
  formContext.value = agent.frontmatter.context || ''
  formTools.value = (agent.frontmatter.tools || []).join(', ')
  formDisallowedTools.value = (agent.frontmatter.disallowed_tools || []).join(', ')
  showFormModal.value = true
}

function openDetail(agent: AgentInfo) {
  agentStore.fetchAgentDetail(agent.path)
  showDetailModal.value = true
}

async function handleSave() {
  const parseList = (s: string) => s.split(',').map(t => t.trim()).filter(Boolean)

  const frontmatter: AgentFrontmatter = {
    name: formName.value,
    description: formDescription.value,
    model: formModel.value || undefined,
    permission_mode: formPermissionMode.value || undefined,
    max_turns: formMaxTurns.value || undefined,
    context: formContext.value || undefined,
    tools: formTools.value.trim() ? parseList(formTools.value) : undefined,
    disallowed_tools: formDisallowedTools.value.trim() ? parseList(formDisallowedTools.value) : undefined,
  }

  try {
    if (editingAgent.value) {
      await agentStore.updateAgent({
        path: editingAgent.value.path,
        frontmatter,
        content: formContent.value,
      })
    } else {
      await agentStore.createAgent({
        name: formName.value,
        scope: formScope.value,
        project_dir: formScope.value === 'project' ? (settingsStore.projectDir || undefined) : undefined,
        frontmatter,
        content: formContent.value,
      })
    }
    showFormModal.value = false
    agentStore.fetchAgents(settingsStore.projectDir || undefined)
  } catch (e: any) {
    console.error('Failed to save agent:', e)
  }
}

async function handleDelete(agent: AgentInfo) {
  if (!confirm(`Delete agent "${agent.name}"?`)) return
  try {
    await agentStore.deleteAgent(agent.path)
  } catch (e: any) {
    console.error('Failed to delete agent:', e)
  }
}

function scopeBadgeClass(scope: string) {
  switch (scope) {
    case 'personal': return 'bg-accent-500/15 text-accent-400'
    case 'project': return 'bg-success-500/15 text-success-500'
    case 'plugin': return 'bg-warning-500/15 text-warning-500'
    default: return 'bg-surface-700 text-surface-400'
  }
}
</script>

<template>
  <div class="h-full overflow-y-auto p-6">
    <div class="max-w-3xl mx-auto">
      <!-- Header -->
      <div class="flex items-center justify-between mb-6">
        <h2 class="text-xl font-semibold">Agents</h2>
        <BaseButton @click="openCreate">
          <Plus class="w-4 h-4" />
          New Agent
        </BaseButton>
      </div>

      <!-- Scope Filter -->
      <div class="flex gap-1 mb-4">
        <button
          v-for="tab in scopeTabs"
          :key="tab.value"
          class="px-3 py-1.5 text-xs font-medium rounded-lg transition-colors"
          :class="scopeFilter === tab.value
            ? 'bg-accent-500/15 text-accent-400'
            : 'text-surface-400 hover:text-surface-200 hover:bg-surface-800'"
          @click="scopeFilter = tab.value"
        >
          {{ tab.label }}
        </button>
      </div>

      <!-- Loading -->
      <LoadingSpinner v-if="agentStore.isLoading" size="lg" />

      <!-- Empty State -->
      <div v-else-if="filteredAgents.length === 0" class="text-center py-12 text-surface-500">
        <Bot class="w-12 h-12 mx-auto mb-3 text-surface-600" />
        <p>No agents found. Create one to add specialized subagents.</p>
      </div>

      <!-- Agent Cards -->
      <div v-else class="space-y-3">
        <div
          v-for="agent in filteredAgents"
          :key="agent.path"
          class="bg-surface-900 border border-surface-800 rounded-lg p-4 hover:border-surface-700 transition-colors"
        >
          <div class="flex items-start justify-between gap-4">
            <div class="min-w-0 flex-1">
              <div class="flex items-center gap-2 mb-1">
                <h3 class="text-sm font-medium text-surface-200 truncate">{{ agent.name }}</h3>
                <span
                  class="px-1.5 py-0.5 text-[10px] font-medium rounded"
                  :class="scopeBadgeClass(agent.scope)"
                >
                  {{ agent.scope }}
                </span>
                <span
                  v-if="agent.plugin_name"
                  class="text-[10px] text-surface-500"
                >
                  via {{ agent.plugin_name }}
                </span>
              </div>
              <p v-if="agent.frontmatter.description" class="text-xs text-surface-400 mb-2 line-clamp-2">
                {{ agent.frontmatter.description }}
              </p>
              <div class="flex items-center gap-2 flex-wrap">
                <span
                  v-if="agent.frontmatter.model"
                  class="px-1.5 py-0.5 text-[10px] rounded bg-surface-800 text-surface-400"
                >
                  {{ agent.frontmatter.model }}
                </span>
                <span
                  v-if="agent.frontmatter.permission_mode"
                  class="px-1.5 py-0.5 text-[10px] rounded bg-surface-800 text-surface-400"
                >
                  {{ agent.frontmatter.permission_mode }}
                </span>
                <span
                  v-if="agent.frontmatter.tools?.length"
                  class="px-1.5 py-0.5 text-[10px] rounded bg-surface-800 text-surface-400"
                >
                  {{ agent.frontmatter.tools.length }} tools
                </span>
                <span
                  v-if="agent.frontmatter.max_turns"
                  class="px-1.5 py-0.5 text-[10px] rounded bg-surface-800 text-surface-400"
                >
                  max {{ agent.frontmatter.max_turns }} turns
                </span>
                <span
                  v-if="agent.frontmatter.context === 'fork'"
                  class="px-1.5 py-0.5 text-[10px] rounded bg-surface-800 text-surface-400"
                >
                  forked
                </span>
              </div>
            </div>
            <div class="flex items-center gap-1 shrink-0">
              <button
                class="p-2 rounded-lg text-surface-400 hover:text-accent-400 hover:bg-surface-800"
                title="View"
                @click="openDetail(agent)"
              >
                <Eye class="w-4 h-4" />
              </button>
              <button
                v-if="agent.scope !== 'plugin'"
                class="p-2 rounded-lg text-surface-400 hover:text-surface-200 hover:bg-surface-800"
                title="Edit"
                @click="openEdit(agent)"
              >
                <Pencil class="w-4 h-4" />
              </button>
              <button
                v-if="agent.scope !== 'plugin'"
                class="p-2 rounded-lg text-surface-400 hover:text-error-500 hover:bg-surface-800"
                title="Delete"
                @click="handleDelete(agent)"
              >
                <Trash2 class="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Create/Edit Modal -->
    <BaseModal
      :title="editingAgent ? 'Edit Agent' : 'New Agent'"
      :show="showFormModal"
      @close="showFormModal = false"
    >
      <div class="space-y-4">
        <div>
          <label class="block text-sm text-surface-300 mb-1">Name</label>
          <input
            v-model="formName"
            type="text"
            class="w-full bg-surface-800 border border-surface-700 rounded-lg px-3 py-2 text-sm text-surface-100 focus:outline-none focus:border-accent-500"
            placeholder="my-agent"
          />
        </div>

        <div v-if="!editingAgent">
          <label class="block text-sm text-surface-300 mb-1">Scope</label>
          <div class="flex gap-3">
            <label class="flex items-center gap-2 text-sm text-surface-300 cursor-pointer">
              <input type="radio" value="personal" v-model="formScope" class="accent-accent-500" />
              Personal
            </label>
            <label class="flex items-center gap-2 text-sm text-surface-300 cursor-pointer">
              <input type="radio" value="project" v-model="formScope" class="accent-accent-500" />
              Project
            </label>
          </div>
        </div>

        <div>
          <label class="block text-sm text-surface-300 mb-1">Description</label>
          <textarea
            v-model="formDescription"
            rows="2"
            class="w-full bg-surface-800 border border-surface-700 rounded-lg px-3 py-2 text-sm text-surface-100 focus:outline-none focus:border-accent-500 resize-none"
            placeholder="When should Claude delegate to this agent..."
          />
        </div>

        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="block text-sm text-surface-300 mb-1">Model</label>
            <select
              v-model="formModel"
              class="w-full bg-surface-800 border border-surface-700 rounded-lg px-3 py-2 text-sm text-surface-100 focus:outline-none focus:border-accent-500"
            >
              <option v-for="m in modelOptions" :key="m.value" :value="m.value">{{ m.label }}</option>
            </select>
          </div>
          <div>
            <label class="block text-sm text-surface-300 mb-1">Permission Mode</label>
            <select
              v-model="formPermissionMode"
              class="w-full bg-surface-800 border border-surface-700 rounded-lg px-3 py-2 text-sm text-surface-100 focus:outline-none focus:border-accent-500"
            >
              <option v-for="pm in permissionModes" :key="pm.value" :value="pm.value">{{ pm.label }}</option>
            </select>
          </div>
        </div>

        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="block text-sm text-surface-300 mb-1">Max Turns</label>
            <input
              v-model.number="formMaxTurns"
              type="number"
              min="1"
              class="w-full bg-surface-800 border border-surface-700 rounded-lg px-3 py-2 text-sm text-surface-100 focus:outline-none focus:border-accent-500"
              placeholder="No limit"
            />
          </div>
          <div>
            <label class="block text-sm text-surface-300 mb-1">Context</label>
            <select
              v-model="formContext"
              class="w-full bg-surface-800 border border-surface-700 rounded-lg px-3 py-2 text-sm text-surface-100 focus:outline-none focus:border-accent-500"
            >
              <option value="">Default</option>
              <option value="fork">Fork (isolated)</option>
            </select>
          </div>
        </div>

        <div>
          <label class="block text-sm text-surface-300 mb-1">Allowed Tools (comma-separated)</label>
          <input
            v-model="formTools"
            type="text"
            class="w-full bg-surface-800 border border-surface-700 rounded-lg px-3 py-2 text-sm text-surface-100 focus:outline-none focus:border-accent-500"
            placeholder="Read, Grep, Glob"
          />
        </div>

        <div>
          <label class="block text-sm text-surface-300 mb-1">Disallowed Tools (comma-separated)</label>
          <input
            v-model="formDisallowedTools"
            type="text"
            class="w-full bg-surface-800 border border-surface-700 rounded-lg px-3 py-2 text-sm text-surface-100 focus:outline-none focus:border-accent-500"
            placeholder="Bash, Write"
          />
        </div>

        <div>
          <label class="block text-sm text-surface-300 mb-1">System Prompt (Markdown)</label>
          <textarea
            v-model="formContent"
            rows="8"
            class="w-full bg-surface-800 border border-surface-700 rounded-lg px-3 py-2 text-sm text-surface-100 focus:outline-none focus:border-accent-500 resize-none font-mono"
            placeholder="The system prompt for this agent..."
          />
        </div>
      </div>

      <template #footer>
        <BaseButton variant="secondary" @click="showFormModal = false">Cancel</BaseButton>
        <BaseButton @click="handleSave" :disabled="!formName.trim()">
          {{ editingAgent ? 'Update' : 'Create' }}
        </BaseButton>
      </template>
    </BaseModal>

    <!-- Detail Modal -->
    <BaseModal
      title="Agent Details"
      :show="showDetailModal"
      @close="showDetailModal = false; agentStore.clearSelection()"
    >
      <div v-if="agentStore.selectedAgent" class="space-y-4">
        <div>
          <div class="flex items-center gap-2 mb-2">
            <h3 class="text-lg font-medium">{{ agentStore.selectedAgent.name }}</h3>
            <span
              class="px-1.5 py-0.5 text-[10px] font-medium rounded"
              :class="scopeBadgeClass(agentStore.selectedAgent.scope)"
            >
              {{ agentStore.selectedAgent.scope }}
            </span>
          </div>
          <p v-if="agentStore.selectedAgent.frontmatter.description" class="text-sm text-surface-400">
            {{ agentStore.selectedAgent.frontmatter.description }}
          </p>
        </div>

        <!-- Config -->
        <div class="bg-surface-800 rounded-lg p-3 space-y-1 text-xs">
          <div v-if="agentStore.selectedAgent.frontmatter.model" class="flex justify-between">
            <span class="text-surface-500">Model</span>
            <span class="text-surface-300">{{ agentStore.selectedAgent.frontmatter.model }}</span>
          </div>
          <div v-if="agentStore.selectedAgent.frontmatter.permission_mode" class="flex justify-between">
            <span class="text-surface-500">Permission Mode</span>
            <span class="text-surface-300">{{ agentStore.selectedAgent.frontmatter.permission_mode }}</span>
          </div>
          <div v-if="agentStore.selectedAgent.frontmatter.max_turns" class="flex justify-between">
            <span class="text-surface-500">Max Turns</span>
            <span class="text-surface-300">{{ agentStore.selectedAgent.frontmatter.max_turns }}</span>
          </div>
          <div v-if="agentStore.selectedAgent.frontmatter.context" class="flex justify-between">
            <span class="text-surface-500">Context</span>
            <span class="text-surface-300">{{ agentStore.selectedAgent.frontmatter.context }}</span>
          </div>
          <div v-if="agentStore.selectedAgent.frontmatter.tools?.length" class="flex justify-between">
            <span class="text-surface-500">Tools</span>
            <span class="text-surface-300">{{ agentStore.selectedAgent.frontmatter.tools.join(', ') }}</span>
          </div>
          <div v-if="agentStore.selectedAgent.frontmatter.disallowed_tools?.length" class="flex justify-between">
            <span class="text-surface-500">Disallowed Tools</span>
            <span class="text-surface-300">{{ agentStore.selectedAgent.frontmatter.disallowed_tools.join(', ') }}</span>
          </div>
          <div class="flex justify-between">
            <span class="text-surface-500">Path</span>
            <span class="text-surface-300 font-mono truncate ml-2">{{ agentStore.selectedAgent.path }}</span>
          </div>
        </div>

        <!-- System Prompt -->
        <div v-if="agentStore.selectedAgent.content">
          <h4 class="text-sm font-medium text-surface-300 mb-2">System Prompt</h4>
          <div class="bg-surface-800 rounded-lg p-3 max-h-64 overflow-y-auto">
            <MarkdownRenderer :content="agentStore.selectedAgent.content" />
          </div>
        </div>
      </div>
    </BaseModal>
  </div>
</template>
