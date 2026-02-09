<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { Plus, Play, GitFork, Trash2, Clock } from 'lucide-vue-next'
import { useSessionStore } from '@/stores/session'
import { useChatStore } from '@/stores/chat'
import { useSettingsStore } from '@/stores/settings'
import BaseButton from '@/components/common/BaseButton.vue'
import BaseModal from '@/components/common/BaseModal.vue'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'

const sessionStore = useSessionStore()
const chatStore = useChatStore()
const settingsStore = useSettingsStore()
const router = useRouter()

const showNewDialog = ref(false)
const newDisplayName = ref('')

onMounted(() => {
  sessionStore.fetchSessions()
})

async function handleCreate() {
  const sessionId = await sessionStore.createSession({
    project_dir: settingsStore.projectDir || '.',
    model: settingsStore.model,
    permission_mode: settingsStore.permissionMode,
    display_name: newDisplayName.value || undefined,
  })
  chatStore.setActiveSession(sessionId)
  chatStore.clearMessages()
  showNewDialog.value = false
  newDisplayName.value = ''
  router.push('/')
}

function resumeSession(session: any) {
  chatStore.setActiveSession(session.session_id)
  chatStore.clearMessages()
  router.push('/')
}

function formatDate(date: string) {
  return new Date(date).toLocaleString()
}
</script>

<template>
  <div class="h-full overflow-y-auto p-6">
    <div class="max-w-3xl mx-auto">
      <div class="flex items-center justify-between mb-6">
        <h2 class="text-xl font-semibold">Sessions</h2>
        <BaseButton @click="showNewDialog = true">
          <Plus class="w-4 h-4" />
          New Session
        </BaseButton>
      </div>

      <LoadingSpinner v-if="sessionStore.isLoading" size="lg" />

      <div v-else-if="sessionStore.sessions.length === 0" class="text-center py-12 text-surface-500">
        <Clock class="w-12 h-12 mx-auto mb-3 text-surface-600" />
        <p>No sessions yet. Start a chat or create one manually.</p>
      </div>

      <div v-else class="space-y-3">
        <div
          v-for="session in sessionStore.sessions"
          :key="session.session_id"
          class="bg-surface-900 border border-surface-800 rounded-lg p-4 hover:border-surface-700 transition-colors"
        >
          <div class="flex items-start justify-between gap-4">
            <div class="min-w-0 flex-1">
              <h3 class="text-sm font-medium text-surface-200 truncate">
                {{ session.display_name || session.session_id.substring(0, 8) }}
              </h3>
              <p class="text-xs text-surface-500 mt-1 font-mono truncate">
                {{ session.project_dir }}
              </p>
              <div class="flex items-center gap-3 mt-2 text-xs text-surface-500">
                <span>{{ session.model.split('-').slice(-2, -1)[0] }}</span>
                <span>{{ session.total_turns }} turns</span>
                <span>${{ session.total_cost_usd.toFixed(4) }}</span>
                <span>{{ formatDate(session.updated_at) }}</span>
              </div>
            </div>
            <div class="flex items-center gap-1 shrink-0">
              <button
                class="p-2 rounded-lg text-surface-400 hover:text-accent-400 hover:bg-surface-800"
                title="Resume"
                @click="resumeSession(session)"
              >
                <Play class="w-4 h-4" />
              </button>
              <button
                class="p-2 rounded-lg text-surface-400 hover:text-surface-200 hover:bg-surface-800"
                title="Fork"
                @click="sessionStore.forkSession(session.session_id)"
              >
                <GitFork class="w-4 h-4" />
              </button>
              <button
                class="p-2 rounded-lg text-surface-400 hover:text-error-500 hover:bg-surface-800"
                title="Delete"
                @click="sessionStore.deleteSession(session.session_id)"
              >
                <Trash2 class="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- New Session Dialog -->
    <BaseModal title="New Session" :show="showNewDialog" @close="showNewDialog = false">
      <div class="space-y-4">
        <div>
          <label class="block text-sm text-surface-300 mb-1">Display Name (optional)</label>
          <input
            v-model="newDisplayName"
            type="text"
            class="w-full bg-surface-800 border border-surface-700 rounded-lg px-3 py-2 text-sm text-surface-100 focus:outline-none focus:border-accent-500"
            placeholder="My session..."
          />
        </div>
        <div>
          <label class="block text-sm text-surface-300 mb-1">Project Directory</label>
          <input
            :value="settingsStore.projectDir || '.'"
            disabled
            class="w-full bg-surface-800 border border-surface-700 rounded-lg px-3 py-2 text-sm text-surface-400"
          />
        </div>
      </div>
      <template #footer>
        <BaseButton variant="secondary" @click="showNewDialog = false">Cancel</BaseButton>
        <BaseButton @click="handleCreate">Create</BaseButton>
      </template>
    </BaseModal>
  </div>
</template>
