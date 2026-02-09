<script setup lang="ts">
import { onMounted, ref, computed } from 'vue'
import { Plus, Wand2, Pencil, Trash2, Eye, X } from 'lucide-vue-next'
import { useSkillStore } from '@/stores/skill'
import { useSettingsStore } from '@/stores/settings'
import type { SkillInfo, SkillFrontmatter } from '@/types/skill'
import BaseButton from '@/components/common/BaseButton.vue'
import BaseModal from '@/components/common/BaseModal.vue'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'
import MarkdownRenderer from '@/components/common/MarkdownRenderer.vue'

const skillStore = useSkillStore()
const settingsStore = useSettingsStore()

const scopeFilter = ref<string>('all')
const showFormModal = ref(false)
const showDetailModal = ref(false)
const editingSkill = ref<SkillInfo | null>(null)

// Form state
const formName = ref('')
const formScope = ref<'personal' | 'project'>('personal')
const formDescription = ref('')
const formContent = ref('')
const formUserInvocable = ref(true)
const formDisableModelInvocation = ref(false)
const formContext = ref('')
const formModel = ref('')
const formAllowedTools = ref<string[]>([])

const filteredSkills = computed(() => {
  if (scopeFilter.value === 'all') return skillStore.skills
  return skillStore.skills.filter(s => s.scope === scopeFilter.value)
})

const scopeTabs = [
  { value: 'all', label: 'All' },
  { value: 'personal', label: 'Personal' },
  { value: 'project', label: 'Project' },
  { value: 'plugin', label: 'Plugin' },
]

onMounted(() => {
  skillStore.fetchSkills(settingsStore.projectDir || undefined)
})

function openCreate() {
  editingSkill.value = null
  formName.value = ''
  formScope.value = 'personal'
  formDescription.value = ''
  formContent.value = ''
  formUserInvocable.value = true
  formDisableModelInvocation.value = false
  formContext.value = ''
  formModel.value = ''
  formAllowedTools.value = []
  showFormModal.value = true
}

function openEdit(skill: SkillInfo) {
  editingSkill.value = skill
  formName.value = skill.frontmatter.name || skill.name
  formScope.value = skill.scope === 'plugin' ? 'personal' : (skill.scope as 'personal' | 'project')
  formDescription.value = skill.frontmatter.description || ''
  formContent.value = skill.content
  formUserInvocable.value = skill.frontmatter.user_invocable !== false
  formDisableModelInvocation.value = skill.frontmatter.disable_model_invocation === true
  formContext.value = skill.frontmatter.context || ''
  formModel.value = skill.frontmatter.model || ''
  formAllowedTools.value = skill.frontmatter.allowed_tools || []
  showFormModal.value = true
}

function openDetail(skill: SkillInfo) {
  skillStore.fetchSkillDetail(skill.path)
  showDetailModal.value = true
}

async function handleSave() {
  const frontmatter: SkillFrontmatter = {
    name: formName.value,
    description: formDescription.value,
    user_invocable: formUserInvocable.value || undefined,
    disable_model_invocation: formDisableModelInvocation.value || undefined,
    context: formContext.value || undefined,
    model: formModel.value || undefined,
    allowed_tools: formAllowedTools.value.length > 0 ? formAllowedTools.value : undefined,
  }

  try {
    if (editingSkill.value) {
      await skillStore.updateSkill({
        path: editingSkill.value.path,
        frontmatter,
        content: formContent.value,
      })
    } else {
      await skillStore.createSkill({
        name: formName.value,
        scope: formScope.value,
        project_dir: formScope.value === 'project' ? (settingsStore.projectDir || undefined) : undefined,
        frontmatter,
        content: formContent.value,
      })
    }
    showFormModal.value = false
    skillStore.fetchSkills(settingsStore.projectDir || undefined)
  } catch (e: any) {
    console.error('Failed to save skill:', e)
  }
}

async function handleDelete(skill: SkillInfo) {
  if (!confirm(`Delete skill "${skill.name}"?`)) return
  try {
    await skillStore.deleteSkill(skill.path)
  } catch (e: any) {
    console.error('Failed to delete skill:', e)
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
        <h2 class="text-xl font-semibold">Skills</h2>
        <BaseButton @click="openCreate">
          <Plus class="w-4 h-4" />
          New Skill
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
      <LoadingSpinner v-if="skillStore.isLoading" size="lg" />

      <!-- Empty State -->
      <div v-else-if="filteredSkills.length === 0" class="text-center py-12 text-surface-500">
        <Wand2 class="w-12 h-12 mx-auto mb-3 text-surface-600" />
        <p>No skills found. Create one to extend Claude's capabilities.</p>
      </div>

      <!-- Skill Cards -->
      <div v-else class="space-y-3">
        <div
          v-for="skill in filteredSkills"
          :key="skill.path"
          class="bg-surface-900 border border-surface-800 rounded-lg p-4 hover:border-surface-700 transition-colors"
        >
          <div class="flex items-start justify-between gap-4">
            <div class="min-w-0 flex-1">
              <div class="flex items-center gap-2 mb-1">
                <h3 class="text-sm font-medium text-surface-200 truncate">{{ skill.name }}</h3>
                <span
                  class="px-1.5 py-0.5 text-[10px] font-medium rounded"
                  :class="scopeBadgeClass(skill.scope)"
                >
                  {{ skill.scope }}
                </span>
                <span
                  v-if="skill.plugin_name"
                  class="text-[10px] text-surface-500"
                >
                  via {{ skill.plugin_name }}
                </span>
              </div>
              <p v-if="skill.frontmatter.description" class="text-xs text-surface-400 mb-2 line-clamp-2">
                {{ skill.frontmatter.description }}
              </p>
              <div class="flex items-center gap-2 flex-wrap">
                <span
                  v-if="skill.frontmatter.user_invocable !== false"
                  class="px-1.5 py-0.5 text-[10px] rounded bg-surface-800 text-surface-400"
                >
                  user-invocable
                </span>
                <span
                  v-if="skill.frontmatter.context === 'fork'"
                  class="px-1.5 py-0.5 text-[10px] rounded bg-surface-800 text-surface-400"
                >
                  forked
                </span>
                <span
                  v-if="skill.frontmatter.model"
                  class="px-1.5 py-0.5 text-[10px] rounded bg-surface-800 text-surface-400"
                >
                  {{ skill.frontmatter.model }}
                </span>
              </div>
            </div>
            <div class="flex items-center gap-1 shrink-0">
              <button
                class="p-2 rounded-lg text-surface-400 hover:text-accent-400 hover:bg-surface-800"
                title="View"
                @click="openDetail(skill)"
              >
                <Eye class="w-4 h-4" />
              </button>
              <button
                v-if="skill.scope !== 'plugin'"
                class="p-2 rounded-lg text-surface-400 hover:text-surface-200 hover:bg-surface-800"
                title="Edit"
                @click="openEdit(skill)"
              >
                <Pencil class="w-4 h-4" />
              </button>
              <button
                v-if="skill.scope !== 'plugin'"
                class="p-2 rounded-lg text-surface-400 hover:text-error-500 hover:bg-surface-800"
                title="Delete"
                @click="handleDelete(skill)"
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
      :title="editingSkill ? 'Edit Skill' : 'New Skill'"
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
            placeholder="my-skill"
          />
        </div>

        <div v-if="!editingSkill">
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
            placeholder="When should Claude use this skill..."
          />
        </div>

        <div class="grid grid-cols-2 gap-4">
          <div class="flex items-center justify-between">
            <span class="text-sm text-surface-300">User Invocable</span>
            <button
              @click="formUserInvocable = !formUserInvocable"
              class="relative inline-flex h-6 w-11 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200"
              :class="formUserInvocable ? 'bg-accent-500' : 'bg-surface-700'"
            >
              <span
                class="pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow transition duration-200"
                :class="formUserInvocable ? 'translate-x-5' : 'translate-x-0'"
              />
            </button>
          </div>
          <div class="flex items-center justify-between">
            <span class="text-sm text-surface-300">Disable Auto-Invoke</span>
            <button
              @click="formDisableModelInvocation = !formDisableModelInvocation"
              class="relative inline-flex h-6 w-11 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200"
              :class="formDisableModelInvocation ? 'bg-accent-500' : 'bg-surface-700'"
            >
              <span
                class="pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow transition duration-200"
                :class="formDisableModelInvocation ? 'translate-x-5' : 'translate-x-0'"
              />
            </button>
          </div>
        </div>

        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="block text-sm text-surface-300 mb-1">Context</label>
            <select
              v-model="formContext"
              class="w-full bg-surface-800 border border-surface-700 rounded-lg px-3 py-2 text-sm text-surface-100 focus:outline-none focus:border-accent-500"
            >
              <option value="">Default</option>
              <option value="fork">Fork (subagent)</option>
            </select>
          </div>
          <div>
            <label class="block text-sm text-surface-300 mb-1">Model Override</label>
            <select
              v-model="formModel"
              class="w-full bg-surface-800 border border-surface-700 rounded-lg px-3 py-2 text-sm text-surface-100 focus:outline-none focus:border-accent-500"
            >
              <option value="">Inherit</option>
              <option value="opus">Opus</option>
              <option value="sonnet">Sonnet</option>
              <option value="haiku">Haiku</option>
            </select>
          </div>
        </div>

        <div>
          <label class="block text-sm text-surface-300 mb-1">Skill Instructions (Markdown)</label>
          <textarea
            v-model="formContent"
            rows="8"
            class="w-full bg-surface-800 border border-surface-700 rounded-lg px-3 py-2 text-sm text-surface-100 focus:outline-none focus:border-accent-500 resize-none font-mono"
            placeholder="Instructions for Claude when this skill is active..."
          />
        </div>
      </div>

      <template #footer>
        <BaseButton variant="secondary" @click="showFormModal = false">Cancel</BaseButton>
        <BaseButton @click="handleSave" :disabled="!formName.trim()">
          {{ editingSkill ? 'Update' : 'Create' }}
        </BaseButton>
      </template>
    </BaseModal>

    <!-- Detail Modal -->
    <BaseModal
      title="Skill Details"
      :show="showDetailModal"
      @close="showDetailModal = false; skillStore.clearSelection()"
    >
      <div v-if="skillStore.selectedSkill" class="space-y-4">
        <div>
          <div class="flex items-center gap-2 mb-2">
            <h3 class="text-lg font-medium">{{ skillStore.selectedSkill.name }}</h3>
            <span
              class="px-1.5 py-0.5 text-[10px] font-medium rounded"
              :class="scopeBadgeClass(skillStore.selectedSkill.scope)"
            >
              {{ skillStore.selectedSkill.scope }}
            </span>
          </div>
          <p v-if="skillStore.selectedSkill.frontmatter.description" class="text-sm text-surface-400">
            {{ skillStore.selectedSkill.frontmatter.description }}
          </p>
        </div>

        <!-- Frontmatter Config -->
        <div class="bg-surface-800 rounded-lg p-3 space-y-1 text-xs">
          <div v-if="skillStore.selectedSkill.frontmatter.user_invocable !== undefined" class="flex justify-between">
            <span class="text-surface-500">User Invocable</span>
            <span class="text-surface-300">{{ skillStore.selectedSkill.frontmatter.user_invocable }}</span>
          </div>
          <div v-if="skillStore.selectedSkill.frontmatter.context" class="flex justify-between">
            <span class="text-surface-500">Context</span>
            <span class="text-surface-300">{{ skillStore.selectedSkill.frontmatter.context }}</span>
          </div>
          <div v-if="skillStore.selectedSkill.frontmatter.model" class="flex justify-between">
            <span class="text-surface-500">Model</span>
            <span class="text-surface-300">{{ skillStore.selectedSkill.frontmatter.model }}</span>
          </div>
          <div v-if="skillStore.selectedSkill.frontmatter.allowed_tools?.length" class="flex justify-between">
            <span class="text-surface-500">Allowed Tools</span>
            <span class="text-surface-300">{{ skillStore.selectedSkill.frontmatter.allowed_tools.join(', ') }}</span>
          </div>
          <div class="flex justify-between">
            <span class="text-surface-500">Path</span>
            <span class="text-surface-300 font-mono truncate ml-2">{{ skillStore.selectedSkill.path }}</span>
          </div>
        </div>

        <!-- Content -->
        <div v-if="skillStore.selectedSkill.content">
          <h4 class="text-sm font-medium text-surface-300 mb-2">Content</h4>
          <div class="bg-surface-800 rounded-lg p-3 max-h-64 overflow-y-auto">
            <MarkdownRenderer :content="skillStore.selectedSkill.content" />
          </div>
        </div>
      </div>
    </BaseModal>
  </div>
</template>
