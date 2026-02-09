import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { InstalledPlugin, MarketplacePlugin, MarketplaceInfo, PluginDetail } from '@/types/plugin'
import { pluginService } from '@/services/pluginService'

export const usePluginStore = defineStore('plugin', () => {
  const installedPlugins = ref<InstalledPlugin[]>([])
  const marketplacePlugins = ref<MarketplacePlugin[]>([])
  const marketplaces = ref<MarketplaceInfo[]>([])
  const selectedPlugin = ref<PluginDetail | null>(null)
  const isLoading = ref(false)
  const isInstalling = ref(false)
  const error = ref<string | null>(null)
  const operationOutput = ref('')

  async function fetchInstalled() {
    isLoading.value = true
    error.value = null
    try {
      const res = await pluginService.listInstalled()
      installedPlugins.value = res.plugins
    } catch (e: any) {
      error.value = e.message || 'Failed to fetch installed plugins'
      console.error('Failed to fetch installed plugins:', e)
    } finally {
      isLoading.value = false
    }
  }

  async function fetchMarketplace(marketplace?: string) {
    isLoading.value = true
    error.value = null
    try {
      const res = await pluginService.listMarketplace(marketplace)
      marketplacePlugins.value = res.plugins
    } catch (e: any) {
      error.value = e.message || 'Failed to fetch marketplace'
      console.error('Failed to fetch marketplace:', e)
    } finally {
      isLoading.value = false
    }
  }

  async function fetchMarketplaces() {
    try {
      const res = await pluginService.listMarketplaces()
      marketplaces.value = res.marketplaces
    } catch (e: any) {
      console.error('Failed to fetch marketplaces:', e)
    }
  }

  async function installPlugin(name: string) {
    isInstalling.value = true
    operationOutput.value = ''
    error.value = null
    try {
      const res = await pluginService.install(name)
      operationOutput.value = res.output
      await fetchInstalled()
      await fetchMarketplace()
    } catch (e: any) {
      error.value = e.message || 'Install failed'
      console.error('Plugin install failed:', e)
    } finally {
      isInstalling.value = false
    }
  }

  async function uninstallPlugin(name: string) {
    isInstalling.value = true
    operationOutput.value = ''
    error.value = null
    try {
      const res = await pluginService.uninstall(name)
      operationOutput.value = res.output
      await fetchInstalled()
      await fetchMarketplace()
    } catch (e: any) {
      error.value = e.message || 'Uninstall failed'
      console.error('Plugin uninstall failed:', e)
    } finally {
      isInstalling.value = false
    }
  }

  async function enablePlugin(name: string) {
    try {
      await pluginService.enable(name)
      await fetchInstalled()
    } catch (e: any) {
      error.value = e.message || 'Enable failed'
      console.error('Plugin enable failed:', e)
    }
  }

  async function disablePlugin(name: string) {
    try {
      await pluginService.disable(name)
      await fetchInstalled()
    } catch (e: any) {
      error.value = e.message || 'Disable failed'
      console.error('Plugin disable failed:', e)
    }
  }

  async function addMarketplace(repo: string) {
    isInstalling.value = true
    error.value = null
    try {
      await pluginService.addMarketplace(repo)
      await fetchMarketplaces()
    } catch (e: any) {
      error.value = e.message || 'Failed to add marketplace'
      console.error('Add marketplace failed:', e)
    } finally {
      isInstalling.value = false
    }
  }

  async function fetchPluginDetail(name: string) {
    try {
      selectedPlugin.value = await pluginService.detail(name)
    } catch (e: any) {
      console.error('Failed to fetch plugin detail:', e)
    }
  }

  function clearSelection() {
    selectedPlugin.value = null
  }

  return {
    installedPlugins,
    marketplacePlugins,
    marketplaces,
    selectedPlugin,
    isLoading,
    isInstalling,
    error,
    operationOutput,
    fetchInstalled,
    fetchMarketplace,
    fetchMarketplaces,
    installPlugin,
    uninstallPlugin,
    enablePlugin,
    disablePlugin,
    addMarketplace,
    fetchPluginDetail,
    clearSelection,
  }
})
