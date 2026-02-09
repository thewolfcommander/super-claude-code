<script setup lang="ts">
import { onMounted, ref, computed } from 'vue'
import {
  Puzzle, Download, Trash2, Power, PowerOff,
  Bot, Wand2, Terminal, Plug, Search, Plus, Store,
  ExternalLink,
} from 'lucide-vue-next'
import { usePluginStore } from '@/stores/plugin'
import type { InstalledPlugin, MarketplacePlugin } from '@/types/plugin'
import BaseButton from '@/components/common/BaseButton.vue'
import BaseModal from '@/components/common/BaseModal.vue'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'

const pluginStore = usePluginStore()

const activeTab = ref<'installed' | 'marketplace'>('installed')
const searchQuery = ref('')
const showAddMarketplace = ref(false)
const newMarketplaceRepo = ref('')
const showDetailModal = ref(false)
const selectedMarketplace = ref('')

const filteredInstalled = computed(() => {
  if (!searchQuery.value) return pluginStore.installedPlugins
  const q = searchQuery.value.toLowerCase()
  return pluginStore.installedPlugins.filter(p =>
    p.name.toLowerCase().includes(q) ||
    (p.metadata?.description || '').toLowerCase().includes(q)
  )
})

const filteredMarketplace = computed(() => {
  if (!searchQuery.value) return pluginStore.marketplacePlugins
  const q = searchQuery.value.toLowerCase()
  return pluginStore.marketplacePlugins.filter(p =>
    p.name.toLowerCase().includes(q) ||
    p.description.toLowerCase().includes(q)
  )
})

onMounted(() => {
  pluginStore.fetchInstalled()
  pluginStore.fetchMarketplaces()
})

function switchTab(tab: 'installed' | 'marketplace') {
  activeTab.value = tab
  searchQuery.value = ''
  if (tab === 'marketplace') {
    pluginStore.fetchMarketplace(selectedMarketplace.value || undefined)
  }
}

function onMarketplaceChange() {
  pluginStore.fetchMarketplace(selectedMarketplace.value || undefined)
}

async function handleInstall(plugin: MarketplacePlugin) {
  const fullId = plugin.marketplace ? `${plugin.name}@${plugin.marketplace}` : plugin.name
  await pluginStore.installPlugin(fullId)
}

async function handleUninstall(plugin: InstalledPlugin) {
  if (!confirm(`Uninstall plugin "${plugin.name}"?`)) return
  await pluginStore.uninstallPlugin(plugin.name)
}

async function handleToggle(plugin: InstalledPlugin) {
  if (plugin.enabled) {
    await pluginStore.disablePlugin(plugin.name)
  } else {
    await pluginStore.enablePlugin(plugin.name)
  }
}

async function handleAddMarketplace() {
  if (!newMarketplaceRepo.value.trim()) return
  await pluginStore.addMarketplace(newMarketplaceRepo.value.trim())
  showAddMarketplace.value = false
  newMarketplaceRepo.value = ''
}

function openDetail(plugin: InstalledPlugin) {
  pluginStore.fetchPluginDetail(plugin.name)
  showDetailModal.value = true
}

function formatDate(dateStr: string) {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString()
}
</script>

<template>
  <div class="h-full overflow-y-auto p-6">
    <div class="max-w-3xl mx-auto">
      <!-- Header -->
      <div class="flex items-center justify-between mb-6">
        <h2 class="text-xl font-semibold">Plugins</h2>
        <BaseButton variant="secondary" size="sm" @click="showAddMarketplace = true">
          <Plus class="w-4 h-4" />
          Add Marketplace
        </BaseButton>
      </div>

      <!-- Tabs -->
      <div class="flex gap-1 mb-4">
        <button
          class="px-4 py-2 text-sm font-medium rounded-lg transition-colors"
          :class="activeTab === 'installed'
            ? 'bg-accent-500/15 text-accent-400'
            : 'text-surface-400 hover:text-surface-200 hover:bg-surface-800'"
          @click="switchTab('installed')"
        >
          Installed
          <span v-if="pluginStore.installedPlugins.length" class="ml-1 text-xs opacity-70">
            ({{ pluginStore.installedPlugins.length }})
          </span>
        </button>
        <button
          class="px-4 py-2 text-sm font-medium rounded-lg transition-colors"
          :class="activeTab === 'marketplace'
            ? 'bg-accent-500/15 text-accent-400'
            : 'text-surface-400 hover:text-surface-200 hover:bg-surface-800'"
          @click="switchTab('marketplace')"
        >
          <Store class="w-4 h-4 inline-block mr-1 -mt-0.5" />
          Marketplace
        </button>
      </div>

      <!-- Search -->
      <div class="relative mb-4">
        <Search class="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-surface-500" />
        <input
          v-model="searchQuery"
          type="text"
          class="w-full bg-surface-800 border border-surface-700 rounded-lg pl-9 pr-3 py-2 text-sm text-surface-100 focus:outline-none focus:border-accent-500"
          :placeholder="activeTab === 'installed' ? 'Search installed plugins...' : 'Search marketplace...'"
        />
      </div>

      <!-- Installing overlay -->
      <div v-if="pluginStore.isInstalling" class="mb-4 bg-accent-500/10 border border-accent-500/30 rounded-lg p-3 flex items-center gap-3">
        <LoadingSpinner size="sm" />
        <span class="text-sm text-accent-400">Processing plugin operation...</span>
      </div>

      <!-- Error -->
      <div v-if="pluginStore.error" class="mb-4 bg-error-500/10 border border-error-500/30 rounded-lg p-3 text-sm text-error-500">
        {{ pluginStore.error }}
      </div>

      <!-- Loading -->
      <LoadingSpinner v-if="pluginStore.isLoading && !pluginStore.isInstalling" size="lg" />

      <!-- ==================== INSTALLED TAB ==================== -->
      <template v-else-if="activeTab === 'installed'">
        <div v-if="filteredInstalled.length === 0" class="text-center py-12 text-surface-500">
          <Puzzle class="w-12 h-12 mx-auto mb-3 text-surface-600" />
          <p>No plugins installed. Browse the marketplace to get started.</p>
        </div>

        <div v-else class="space-y-3">
          <div
            v-for="plugin in filteredInstalled"
            :key="plugin.name"
            class="bg-surface-900 border border-surface-800 rounded-lg p-4 hover:border-surface-700 transition-colors"
          >
            <div class="flex items-start justify-between gap-4">
              <div class="min-w-0 flex-1">
                <div class="flex items-center gap-2 mb-1">
                  <h3 class="text-sm font-medium text-surface-200">{{ plugin.name }}</h3>
                  <span v-if="plugin.version" class="text-[10px] text-surface-500 font-mono">
                    v{{ plugin.version }}
                  </span>
                  <span
                    class="px-1.5 py-0.5 text-[10px] font-medium rounded"
                    :class="plugin.enabled ? 'bg-success-500/15 text-success-500' : 'bg-surface-700 text-surface-500'"
                  >
                    {{ plugin.enabled ? 'enabled' : 'disabled' }}
                  </span>
                </div>
                <p v-if="plugin.metadata?.description" class="text-xs text-surface-400 mb-2 line-clamp-2">
                  {{ plugin.metadata.description }}
                </p>
                <div class="flex items-center gap-2 flex-wrap">
                  <span class="text-[10px] text-surface-500">{{ plugin.marketplace }}</span>
                  <span v-if="plugin.has_skills" class="px-1.5 py-0.5 text-[10px] rounded bg-surface-800 text-surface-400 flex items-center gap-1">
                    <Wand2 class="w-3 h-3" /> skills
                  </span>
                  <span v-if="plugin.has_agents" class="px-1.5 py-0.5 text-[10px] rounded bg-surface-800 text-surface-400 flex items-center gap-1">
                    <Bot class="w-3 h-3" /> agents
                  </span>
                  <span v-if="plugin.has_commands" class="px-1.5 py-0.5 text-[10px] rounded bg-surface-800 text-surface-400 flex items-center gap-1">
                    <Terminal class="w-3 h-3" /> commands
                  </span>
                  <span v-if="plugin.has_mcp" class="px-1.5 py-0.5 text-[10px] rounded bg-surface-800 text-surface-400 flex items-center gap-1">
                    <Plug class="w-3 h-3" /> MCP
                  </span>
                  <span v-if="plugin.installed_at" class="text-[10px] text-surface-500">
                    installed {{ formatDate(plugin.installed_at) }}
                  </span>
                </div>
              </div>
              <div class="flex items-center gap-1 shrink-0">
                <button
                  class="p-2 rounded-lg text-surface-400 hover:text-accent-400 hover:bg-surface-800"
                  title="Details"
                  @click="openDetail(plugin)"
                >
                  <ExternalLink class="w-4 h-4" />
                </button>
                <button
                  class="p-2 rounded-lg transition-colors"
                  :class="plugin.enabled
                    ? 'text-success-500 hover:text-warning-500 hover:bg-surface-800'
                    : 'text-surface-500 hover:text-success-500 hover:bg-surface-800'"
                  :title="plugin.enabled ? 'Disable' : 'Enable'"
                  @click="handleToggle(plugin)"
                >
                  <component :is="plugin.enabled ? Power : PowerOff" class="w-4 h-4" />
                </button>
                <button
                  class="p-2 rounded-lg text-surface-400 hover:text-error-500 hover:bg-surface-800"
                  title="Uninstall"
                  @click="handleUninstall(plugin)"
                >
                  <Trash2 class="w-4 h-4" />
                </button>
              </div>
            </div>
          </div>
        </div>
      </template>

      <!-- ==================== MARKETPLACE TAB ==================== -->
      <template v-else-if="activeTab === 'marketplace'">
        <!-- Marketplace Selector -->
        <div v-if="pluginStore.marketplaces.length > 0" class="mb-4">
          <select
            v-model="selectedMarketplace"
            @change="onMarketplaceChange"
            class="bg-surface-800 border border-surface-700 rounded-lg px-3 py-2 text-sm text-surface-100 focus:outline-none focus:border-accent-500"
          >
            <option value="">All Marketplaces</option>
            <option v-for="mp in pluginStore.marketplaces" :key="mp.name" :value="mp.name">
              {{ mp.name }} ({{ mp.repo }})
            </option>
          </select>
        </div>

        <div v-if="filteredMarketplace.length === 0" class="text-center py-12 text-surface-500">
          <Store class="w-12 h-12 mx-auto mb-3 text-surface-600" />
          <p>No marketplace plugins available. Add a marketplace source to browse plugins.</p>
        </div>

        <div v-else class="space-y-3">
          <div
            v-for="plugin in filteredMarketplace"
            :key="`${plugin.marketplace}-${plugin.name}`"
            class="bg-surface-900 border border-surface-800 rounded-lg p-4 hover:border-surface-700 transition-colors"
          >
            <div class="flex items-start justify-between gap-4">
              <div class="min-w-0 flex-1">
                <div class="flex items-center gap-2 mb-1">
                  <h3 class="text-sm font-medium text-surface-200">{{ plugin.name }}</h3>
                  <span v-if="plugin.version" class="text-[10px] text-surface-500 font-mono">
                    v{{ plugin.version }}
                  </span>
                  <span
                    v-if="plugin.is_installed"
                    class="px-1.5 py-0.5 text-[10px] font-medium rounded bg-success-500/15 text-success-500"
                  >
                    installed
                  </span>
                  <span
                    v-if="plugin.is_external"
                    class="px-1.5 py-0.5 text-[10px] font-medium rounded bg-warning-500/15 text-warning-500"
                  >
                    external
                  </span>
                </div>
                <p v-if="plugin.description" class="text-xs text-surface-400 mb-2 line-clamp-2">
                  {{ plugin.description }}
                </p>
                <div class="flex items-center gap-2 flex-wrap">
                  <span v-if="plugin.author" class="text-[10px] text-surface-500">
                    by {{ plugin.author.name }}
                  </span>
                  <span class="text-[10px] text-surface-500">{{ plugin.marketplace }}</span>
                  <span v-if="plugin.has_skills" class="px-1.5 py-0.5 text-[10px] rounded bg-surface-800 text-surface-400 flex items-center gap-1">
                    <Wand2 class="w-3 h-3" /> skills
                  </span>
                  <span v-if="plugin.has_agents" class="px-1.5 py-0.5 text-[10px] rounded bg-surface-800 text-surface-400 flex items-center gap-1">
                    <Bot class="w-3 h-3" /> agents
                  </span>
                  <span v-if="plugin.has_commands" class="px-1.5 py-0.5 text-[10px] rounded bg-surface-800 text-surface-400 flex items-center gap-1">
                    <Terminal class="w-3 h-3" /> commands
                  </span>
                  <span v-if="plugin.has_mcp" class="px-1.5 py-0.5 text-[10px] rounded bg-surface-800 text-surface-400 flex items-center gap-1">
                    <Plug class="w-3 h-3" /> MCP
                  </span>
                </div>
              </div>
              <div class="shrink-0">
                <BaseButton
                  v-if="!plugin.is_installed"
                  size="sm"
                  @click="handleInstall(plugin)"
                  :disabled="pluginStore.isInstalling"
                >
                  <Download class="w-4 h-4" />
                  Install
                </BaseButton>
                <span v-else class="text-xs text-success-500 font-medium px-3 py-1.5">
                  Installed
                </span>
              </div>
            </div>
          </div>
        </div>
      </template>

      <!-- Marketplace Sources -->
      <div v-if="pluginStore.marketplaces.length > 0" class="mt-8">
        <h3 class="text-sm font-medium text-surface-400 mb-3">Marketplace Sources</h3>
        <div class="space-y-2">
          <div
            v-for="mp in pluginStore.marketplaces"
            :key="mp.name"
            class="bg-surface-900 border border-surface-800 rounded-lg px-4 py-3 flex items-center justify-between text-xs"
          >
            <div>
              <span class="text-surface-200 font-medium">{{ mp.name }}</span>
              <span v-if="mp.repo" class="text-surface-500 ml-2 font-mono">{{ mp.repo }}</span>
            </div>
            <span v-if="mp.last_updated" class="text-surface-500">
              updated {{ formatDate(mp.last_updated) }}
            </span>
          </div>
        </div>
      </div>
    </div>

    <!-- Add Marketplace Modal -->
    <BaseModal title="Add Marketplace" :show="showAddMarketplace" @close="showAddMarketplace = false">
      <div class="space-y-4">
        <div>
          <label class="block text-sm text-surface-300 mb-1">GitHub Repository</label>
          <input
            v-model="newMarketplaceRepo"
            type="text"
            class="w-full bg-surface-800 border border-surface-700 rounded-lg px-3 py-2 text-sm text-surface-100 focus:outline-none focus:border-accent-500"
            placeholder="owner/repo"
          />
          <p class="text-xs text-surface-500 mt-1">Enter the GitHub owner/repo for the marketplace (e.g., anthropics/claude-plugins-official)</p>
        </div>
      </div>
      <template #footer>
        <BaseButton variant="secondary" @click="showAddMarketplace = false">Cancel</BaseButton>
        <BaseButton @click="handleAddMarketplace" :disabled="!newMarketplaceRepo.trim() || pluginStore.isInstalling">
          Add
        </BaseButton>
      </template>
    </BaseModal>

    <!-- Plugin Detail Modal -->
    <BaseModal
      title="Plugin Details"
      :show="showDetailModal"
      @close="showDetailModal = false; pluginStore.clearSelection()"
    >
      <div v-if="pluginStore.selectedPlugin" class="space-y-4">
        <div>
          <h3 class="text-lg font-medium mb-1">{{ pluginStore.selectedPlugin.name }}</h3>
          <p v-if="pluginStore.selectedPlugin.metadata?.description" class="text-sm text-surface-400">
            {{ pluginStore.selectedPlugin.metadata.description }}
          </p>
        </div>

        <div class="bg-surface-800 rounded-lg p-3 space-y-1 text-xs">
          <div v-if="pluginStore.selectedPlugin.metadata?.version" class="flex justify-between">
            <span class="text-surface-500">Version</span>
            <span class="text-surface-300">{{ pluginStore.selectedPlugin.metadata.version }}</span>
          </div>
          <div v-if="pluginStore.selectedPlugin.metadata?.author" class="flex justify-between">
            <span class="text-surface-500">Author</span>
            <span class="text-surface-300">{{ pluginStore.selectedPlugin.metadata.author.name }}</span>
          </div>
          <div class="flex justify-between">
            <span class="text-surface-500">Path</span>
            <span class="text-surface-300 font-mono truncate ml-2">{{ pluginStore.selectedPlugin.install_path }}</span>
          </div>
        </div>

        <!-- Skills -->
        <div v-if="pluginStore.selectedPlugin.skills.length > 0">
          <h4 class="text-sm font-medium text-surface-300 mb-2 flex items-center gap-1">
            <Wand2 class="w-3.5 h-3.5" /> Skills ({{ pluginStore.selectedPlugin.skills.length }})
          </h4>
          <div class="flex flex-wrap gap-1.5">
            <span
              v-for="s in pluginStore.selectedPlugin.skills"
              :key="s"
              class="px-2 py-1 text-xs rounded bg-surface-800 text-surface-300"
            >
              {{ s }}
            </span>
          </div>
        </div>

        <!-- Agents -->
        <div v-if="pluginStore.selectedPlugin.agents.length > 0">
          <h4 class="text-sm font-medium text-surface-300 mb-2 flex items-center gap-1">
            <Bot class="w-3.5 h-3.5" /> Agents ({{ pluginStore.selectedPlugin.agents.length }})
          </h4>
          <div class="flex flex-wrap gap-1.5">
            <span
              v-for="a in pluginStore.selectedPlugin.agents"
              :key="a"
              class="px-2 py-1 text-xs rounded bg-surface-800 text-surface-300"
            >
              {{ a }}
            </span>
          </div>
        </div>

        <!-- Commands -->
        <div v-if="pluginStore.selectedPlugin.commands.length > 0">
          <h4 class="text-sm font-medium text-surface-300 mb-2 flex items-center gap-1">
            <Terminal class="w-3.5 h-3.5" /> Commands ({{ pluginStore.selectedPlugin.commands.length }})
          </h4>
          <div class="flex flex-wrap gap-1.5">
            <span
              v-for="c in pluginStore.selectedPlugin.commands"
              :key="c"
              class="px-2 py-1 text-xs rounded bg-surface-800 text-surface-300"
            >
              /{{ c }}
            </span>
          </div>
        </div>

        <!-- MCP -->
        <div v-if="pluginStore.selectedPlugin.has_mcp" class="flex items-center gap-2 text-sm text-surface-300">
          <Plug class="w-4 h-4" />
          <span>Provides MCP server</span>
        </div>
      </div>
    </BaseModal>
  </div>
</template>
