<script setup lang="ts">
import { onMounted } from 'vue'
import { RouterView } from 'vue-router'
import AppSidebar from '@/components/layout/AppSidebar.vue'
import AppHeader from '@/components/layout/AppHeader.vue'
import AppFooter from '@/components/layout/AppFooter.vue'
import { useWebSocket } from '@/composables/useWebSocket'
import { useSettingsStore } from '@/stores/settings'
import { useProjectStore } from '@/stores/project'

const { connect } = useWebSocket()
const settingsStore = useSettingsStore()
const projectStore = useProjectStore()

onMounted(() => {
  connect()
  settingsStore.loadFromStorage()
  projectStore.loadFromStorage()
  settingsStore.fetchCliStatus()
  settingsStore.fetchConfig()
  settingsStore.fetchModels()
  settingsStore.fetchTools()
})
</script>

<template>
  <div class="flex h-screen bg-surface-950 text-surface-100">
    <AppSidebar />
    <div class="flex flex-col flex-1 min-w-0">
      <AppHeader />
      <main class="flex-1 overflow-hidden">
        <RouterView />
      </main>
      <AppFooter />
    </div>
  </div>
</template>
