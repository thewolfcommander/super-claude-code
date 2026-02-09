<script setup lang="ts">
import { onMounted, ref } from 'vue'
import {
  GitBranch,
  GitCommit,
  Plus,
  RefreshCw,
  FileText,
} from 'lucide-vue-next'
import { useGitOps } from '@/composables/useGitOps'
import { useProjectStore } from '@/stores/project'
import BaseButton from '@/components/common/BaseButton.vue'
import BaseModal from '@/components/common/BaseModal.vue'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'

const projectStore = useProjectStore()
const {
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
} = useGitOps()

const showCommitDialog = ref(false)
const commitMessage = ref('')
const activeTab = ref<'status' | 'diff' | 'log'>('status')

onMounted(() => refresh())

function refresh() {
  if (!projectStore.projectDir) return
  fetchStatus(projectStore.projectDir)
  fetchBranches(projectStore.projectDir)
  fetchCommits(projectStore.projectDir)
}

function showDiff() {
  activeTab.value = 'diff'
  fetchDiff(projectStore.projectDir)
}

async function handleCommit() {
  if (!commitMessage.value.trim()) return
  await commit(projectStore.projectDir, commitMessage.value)
  commitMessage.value = ''
  showCommitDialog.value = false
  refresh()
}
</script>

<template>
  <div class="h-full overflow-y-auto p-6">
    <div class="max-w-4xl mx-auto">
      <div class="flex items-center justify-between mb-6">
        <h2 class="text-xl font-semibold">Git</h2>
        <div class="flex gap-2">
          <BaseButton variant="secondary" @click="refresh">
            <RefreshCw class="w-4 h-4" />
            Refresh
          </BaseButton>
          <BaseButton @click="showCommitDialog = true">
            <GitCommit class="w-4 h-4" />
            Commit
          </BaseButton>
        </div>
      </div>

      <div v-if="!projectStore.projectDir" class="text-center py-12 text-surface-500">
        Set a project directory first
      </div>

      <template v-else>
        <!-- Branch info -->
        <div v-if="status" class="bg-surface-900 border border-surface-800 rounded-lg p-4 mb-4">
          <div class="flex items-center gap-2 mb-3">
            <GitBranch class="w-4 h-4 text-accent-400" />
            <span class="text-sm font-medium">{{ status.branch }}</span>
          </div>
          <div class="grid grid-cols-3 gap-3 text-sm">
            <div class="text-center p-2 bg-surface-800 rounded">
              <div class="text-green-400 font-medium">{{ status.staged?.length || 0 }}</div>
              <div class="text-xs text-surface-500">Staged</div>
            </div>
            <div class="text-center p-2 bg-surface-800 rounded">
              <div class="text-yellow-400 font-medium">{{ status.unstaged?.length || 0 }}</div>
              <div class="text-xs text-surface-500">Modified</div>
            </div>
            <div class="text-center p-2 bg-surface-800 rounded">
              <div class="text-red-400 font-medium">{{ status.untracked?.length || 0 }}</div>
              <div class="text-xs text-surface-500">Untracked</div>
            </div>
          </div>
        </div>

        <!-- Tabs -->
        <div class="flex gap-1 mb-4 border-b border-surface-800">
          <button
            v-for="tab in (['status', 'diff', 'log'] as const)"
            :key="tab"
            class="px-4 py-2 text-sm capitalize transition-colors"
            :class="activeTab === tab ? 'text-accent-400 border-b-2 border-accent-400' : 'text-surface-400 hover:text-surface-200'"
            @click="tab === 'diff' ? showDiff() : activeTab = tab"
          >
            {{ tab }}
          </button>
        </div>

        <!-- Status tab -->
        <div v-if="activeTab === 'status' && status" class="space-y-2">
          <div v-for="f in [...(status.staged || []), ...(status.unstaged || []), ...(status.untracked || [])]" :key="f"
            class="flex items-center gap-2 text-sm py-1 px-3 rounded bg-surface-900">
            <FileText class="w-4 h-4 text-surface-500" />
            <span class="font-mono text-xs text-surface-300">{{ f }}</span>
          </div>
          <p v-if="!status.staged?.length && !status.unstaged?.length && !status.untracked?.length" class="text-surface-500 text-sm py-4 text-center">
            Working tree clean
          </p>
        </div>

        <!-- Diff tab -->
        <div v-if="activeTab === 'diff'">
          <pre v-if="diff" class="text-xs font-mono bg-surface-900 rounded-lg p-4 overflow-x-auto max-h-96 overflow-y-auto text-surface-300">{{ diff }}</pre>
          <p v-else class="text-surface-500 text-sm py-4 text-center">No changes to show</p>
        </div>

        <!-- Log tab -->
        <div v-if="activeTab === 'log'" class="space-y-2">
          <div v-for="c in commits" :key="c.hash"
            class="flex items-start gap-3 text-sm py-2 px-3 rounded bg-surface-900">
            <span class="font-mono text-xs text-accent-400 shrink-0">{{ c.short_hash }}</span>
            <span class="text-surface-300 flex-1 truncate">{{ c.message }}</span>
            <span class="text-xs text-surface-500 shrink-0">{{ c.author }}</span>
          </div>
        </div>
      </template>
    </div>

    <!-- Commit Dialog -->
    <BaseModal title="Create Commit" :show="showCommitDialog" @close="showCommitDialog = false">
      <div>
        <label class="block text-sm text-surface-300 mb-1">Commit Message</label>
        <textarea
          v-model="commitMessage"
          rows="3"
          class="w-full bg-surface-800 border border-surface-700 rounded-lg px-3 py-2 text-sm text-surface-100 focus:outline-none focus:border-accent-500 resize-none"
          placeholder="Describe your changes..."
        />
      </div>
      <template #footer>
        <BaseButton variant="secondary" @click="showCommitDialog = false">Cancel</BaseButton>
        <BaseButton :disabled="!commitMessage.trim()" :loading="isLoading" @click="handleCommit">Commit</BaseButton>
      </template>
    </BaseModal>
  </div>
</template>
