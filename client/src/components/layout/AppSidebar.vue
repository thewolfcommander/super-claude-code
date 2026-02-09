<script setup lang="ts">
import { useRoute } from 'vue-router'
import {
  MessageSquare,
  Clock,
  FolderOpen,
  GitBranch,
  Settings,
  Rocket,
  Wand2,
  Bot,
  Puzzle,
} from 'lucide-vue-next'

const route = useRoute()

const navItems = [
  { name: 'chat', path: '/', icon: MessageSquare, label: 'Chat' },
  { name: 'sessions', path: '/sessions', icon: Clock, label: 'Sessions' },
  { name: 'files', path: '/files', icon: FolderOpen, label: 'Files' },
  { name: 'git', path: '/git', icon: GitBranch, label: 'Git' },
  { name: 'deploy', path: '/deploy', icon: Rocket, label: 'Deploy' },
  { name: 'skills', path: '/skills', icon: Wand2, label: 'Skills' },
  { name: 'agents', path: '/agents', icon: Bot, label: 'Agents' },
  { name: 'plugins', path: '/plugins', icon: Puzzle, label: 'Plugins' },
  { name: 'settings', path: '/settings', icon: Settings, label: 'Settings' },
]

function isActive(item: typeof navItems[0]): boolean {
  if (item.path === '/') return route.path === '/'
  return route.path.startsWith(item.path)
}
</script>

<template>
  <aside class="w-16 lg:w-56 bg-surface-900 border-r border-surface-800 flex flex-col shrink-0">
    <!-- Logo -->
    <div class="h-14 flex items-center justify-center lg:justify-start lg:px-4 border-b border-surface-800">
      <div class="w-8 h-8 rounded-lg bg-accent-500 flex items-center justify-center font-bold text-white text-sm">
        CC
      </div>
      <span class="hidden lg:block ml-3 font-semibold text-sm">Claude Dashboard</span>
    </div>

    <!-- Navigation -->
    <nav class="flex-1 py-3 space-y-1 px-2">
      <router-link
        v-for="item in navItems"
        :key="item.name"
        :to="item.path"
        class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors"
        :class="[
          isActive(item)
            ? 'bg-accent-500/15 text-accent-400'
            : 'text-surface-400 hover:text-surface-200 hover:bg-surface-800',
        ]"
      >
        <component :is="item.icon" class="w-5 h-5 shrink-0" />
        <span class="hidden lg:block">{{ item.label }}</span>
      </router-link>
    </nav>

    <!-- Version -->
    <div class="p-3 text-xs text-surface-500 text-center lg:text-left lg:px-5">
      v0.1.0
    </div>
  </aside>
</template>
