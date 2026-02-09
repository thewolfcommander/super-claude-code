import { api } from './api'
import type { InstalledPlugin, MarketplacePlugin, MarketplaceInfo, PluginDetail } from '@/types/plugin'

export const pluginService = {
  listInstalled: () =>
    api.get<{ plugins: InstalledPlugin[] }>('/plugins/installed'),

  listMarketplace: (marketplace?: string) => {
    const qs = marketplace ? `?marketplace=${encodeURIComponent(marketplace)}` : ''
    return api.get<{ plugins: MarketplacePlugin[] }>(`/plugins/marketplace${qs}`)
  },

  listMarketplaces: () =>
    api.get<{ marketplaces: MarketplaceInfo[] }>('/plugins/marketplaces'),

  install: (pluginName: string) =>
    api.post<{ status: string; output: string }>('/plugins/install', { plugin_name: pluginName }),

  uninstall: (pluginName: string) =>
    api.post<{ status: string; output: string }>('/plugins/uninstall', { plugin_name: pluginName }),

  enable: (pluginName: string) =>
    api.post<{ status: string; output: string }>('/plugins/enable', { plugin_name: pluginName }),

  disable: (pluginName: string) =>
    api.post<{ status: string; output: string }>('/plugins/disable', { plugin_name: pluginName }),

  addMarketplace: (repo: string) =>
    api.post<{ status: string; output: string }>('/plugins/marketplaces/add', { repo }),

  detail: (name: string) =>
    api.get<PluginDetail>(`/plugins/${encodeURIComponent(name)}/detail`),
}
