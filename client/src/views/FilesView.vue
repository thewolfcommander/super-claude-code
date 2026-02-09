<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import {
  FolderOpen, File, ChevronRight, ChevronDown,
  Play, Square, RefreshCw,
  Monitor, Code, ExternalLink,
} from 'lucide-vue-next'
import { useFileExplorer, type FileNode } from '@/composables/useFileExplorer'
import { useCodeServer } from '@/composables/useCodeServer'
import { useProjectStore } from '@/stores/project'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'

const projectStore = useProjectStore()
const { tree, currentFile, isLoading: fileLoading, browse, readFile } = useFileExplorer()
const {
  status: csStatus,
  isLoading: csLoading,
  error: csError,
  iframeUrl,
  canStart,
  needsRestart,
  ensureRunning,
  start,
  stop,
  restart,
} = useCodeServer()

const viewMode = ref<'ide' | 'browser'>('ide')
const expandedDirs = ref<Set<string>>(new Set())

onMounted(async () => {
  // Fetch status and auto-start if installed + not running + project dir set
  await ensureRunning()
  if (!csStatus.value.installed) {
    viewMode.value = 'browser'
  }
  if (projectStore.projectDir) {
    browse(projectStore.projectDir, 3)
  }
})

watch(() => projectStore.projectDir, (dir) => {
  if (dir) browse(dir, 3)
})

function toggleDir(node: FileNode) {
  if (expandedDirs.value.has(node.path)) {
    expandedDirs.value.delete(node.path)
  } else {
    expandedDirs.value.add(node.path)
  }
}

function handleFileClick(node: FileNode) {
  if (node.is_dir) {
    toggleDir(node)
  } else {
    readFile(node.path)
  }
}

function formatSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1048576) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / 1048576).toFixed(1)} MB`
}
</script>

<template>
  <div class="h-full flex flex-col">
    <!-- Toolbar -->
    <div class="flex items-center gap-3 px-4 py-2 border-b border-surface-800 bg-surface-900 shrink-0">
      <!-- View mode toggle -->
      <div v-if="csStatus.installed" class="flex rounded-lg overflow-hidden border border-surface-700">
        <button
          class="px-3 py-1 text-xs flex items-center gap-1.5 transition-colors"
          :class="viewMode === 'ide'
            ? 'bg-accent-500 text-white'
            : 'bg-surface-800 text-surface-400 hover:text-surface-200'"
          @click="viewMode = 'ide'"
        >
          <Monitor class="w-3.5 h-3.5" />
          IDE
        </button>
        <button
          class="px-3 py-1 text-xs flex items-center gap-1.5 transition-colors"
          :class="viewMode === 'browser'
            ? 'bg-accent-500 text-white'
            : 'bg-surface-800 text-surface-400 hover:text-surface-200'"
          @click="viewMode = 'browser'"
        >
          <Code class="w-3.5 h-3.5" />
          Browser
        </button>
      </div>

      <div class="ml-auto flex items-center gap-2">
        <!-- Status dot -->
        <span
          v-if="csStatus.installed"
          class="flex items-center gap-1.5 text-xs"
          :class="csStatus.running ? 'text-success-500' : 'text-surface-500'"
        >
          <span
            class="w-2 h-2 rounded-full"
            :class="csStatus.running ? 'bg-success-500' : 'bg-surface-600'"
          />
          {{ csStatus.running ? 'Running' : 'Stopped' }}
        </span>

        <!-- Start button -->
        <button
          v-if="canStart && viewMode === 'ide'"
          class="flex items-center gap-1.5 px-3 py-1 rounded-lg text-xs font-medium bg-accent-500 text-white hover:bg-accent-600 transition-colors disabled:opacity-50"
          :disabled="csLoading"
          @click="start"
        >
          <LoadingSpinner v-if="csLoading" size="sm" />
          <Play v-else class="w-3.5 h-3.5" />
          Start IDE
        </button>

        <!-- Restart button -->
        <button
          v-if="needsRestart"
          class="flex items-center gap-1.5 px-3 py-1 rounded-lg text-xs font-medium bg-surface-700 text-surface-200 hover:bg-surface-600 transition-colors disabled:opacity-50"
          :disabled="csLoading"
          @click="restart"
        >
          <LoadingSpinner v-if="csLoading" size="sm" />
          <RefreshCw v-else class="w-3.5 h-3.5" />
          Restart
        </button>

        <!-- Stop button -->
        <button
          v-if="csStatus.running"
          class="flex items-center gap-1.5 px-2 py-1 rounded-lg text-xs text-surface-400 hover:text-error-500 hover:bg-surface-800 transition-colors disabled:opacity-50"
          :disabled="csLoading"
          @click="stop"
        >
          <Square class="w-3.5 h-3.5" />
          Stop
        </button>

        <!-- Open in tab -->
        <a
          v-if="iframeUrl"
          :href="iframeUrl"
          target="_blank"
          class="flex items-center gap-1 px-2 py-1 rounded-lg text-xs text-surface-400 hover:text-accent-400 hover:bg-surface-800 transition-colors"
        >
          <ExternalLink class="w-3.5 h-3.5" />
        </a>
      </div>
    </div>

    <!-- Error banner -->
    <div
      v-if="csError"
      class="px-4 py-2 bg-error-500/10 text-error-500 text-xs border-b border-surface-800 shrink-0"
    >
      {{ csError }}
    </div>

    <!-- Main content -->
    <div class="flex-1 overflow-hidden">
      <!-- IDE Mode -->
      <template v-if="viewMode === 'ide'">
        <!-- code-server running: iframe -->
        <iframe
          v-if="iframeUrl"
          :src="iframeUrl"
          class="w-full h-full border-0"
          allow="clipboard-read; clipboard-write"
        />

        <!-- Installed but not running -->
        <div
          v-else-if="csStatus.installed && !csStatus.running"
          class="flex flex-col items-center justify-center h-full text-surface-500"
        >
          <Monitor class="w-12 h-12 mb-4 text-surface-600" />
          <h3 class="text-lg font-medium text-surface-300 mb-2">VS Code IDE</h3>
          <p class="text-sm mb-4 text-center max-w-md">
            Launch the full VS Code editor for your project directory.
          </p>
          <button
            v-if="canStart"
            class="flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium bg-accent-500 text-white hover:bg-accent-600 transition-colors disabled:opacity-50"
            :disabled="csLoading"
            @click="start"
          >
            <LoadingSpinner v-if="csLoading" size="sm" />
            <Play v-else class="w-4 h-4" />
            Start IDE
          </button>
          <p v-if="!projectStore.projectDir" class="text-xs text-surface-500 mt-3">
            Set a project directory in the header first.
          </p>
        </div>

        <!-- Loading state -->
        <div
          v-else-if="csLoading"
          class="flex flex-col items-center justify-center h-full text-surface-500"
        >
          <LoadingSpinner size="lg" />
          <p class="text-sm mt-4">Starting code-server...</p>
        </div>

        <!-- Not installed -->
        <div
          v-else
          class="flex flex-col items-center justify-center h-full text-surface-500"
        >
          <Monitor class="w-12 h-12 mb-4 text-surface-600" />
          <h3 class="text-lg font-medium text-surface-300 mb-2">VS Code IDE Not Available</h3>
          <p class="text-sm mb-4 text-center max-w-md">
            Install code-server for a full VS Code editing experience in the browser.
          </p>
          <div class="bg-surface-800 rounded-lg p-4 text-sm font-mono text-surface-300 mb-4">
            <p class="text-xs text-surface-500 mb-2 font-sans">Install with:</p>
            <code>curl -fsSL https://code-server.dev/install.sh | sh</code>
          </div>
          <button
            class="text-xs text-accent-400 hover:text-accent-300 transition-colors"
            @click="viewMode = 'browser'"
          >
            Use file browser instead
          </button>
        </div>
      </template>

      <!-- Browser Mode: existing file viewer -->
      <template v-else>
        <div class="h-full flex">
          <!-- File tree -->
          <div class="w-72 border-r border-surface-800 overflow-y-auto p-3 shrink-0">
            <h3 class="text-sm font-medium text-surface-300 mb-3 px-2">Files</h3>

            <div v-if="!projectStore.projectDir" class="text-center py-8 text-surface-500 text-sm">
              Set a project directory first
            </div>

            <LoadingSpinner v-else-if="fileLoading && tree.length === 0" size="md" />

            <div v-else class="space-y-0.5">
              <template v-for="node in tree" :key="node.path">
                <button
                  class="w-full flex items-center gap-1.5 px-2 py-1 rounded text-xs text-left hover:bg-surface-800 transition-colors"
                  :class="currentFile?.path === node.path ? 'bg-surface-800 text-accent-400' : 'text-surface-300'"
                  @click="handleFileClick(node)"
                >
                  <template v-if="node.is_dir">
                    <component :is="expandedDirs.has(node.path) ? ChevronDown : ChevronRight" class="w-3 h-3 text-surface-500 shrink-0" />
                    <FolderOpen class="w-3.5 h-3.5 text-yellow-500 shrink-0" />
                  </template>
                  <template v-else>
                    <span class="w-3 shrink-0" />
                    <File class="w-3.5 h-3.5 text-surface-500 shrink-0" />
                  </template>
                  <span class="truncate">{{ node.name }}</span>
                  <span v-if="!node.is_dir" class="text-surface-600 ml-auto shrink-0">{{ formatSize(node.size) }}</span>
                </button>

                <!-- Children -->
                <div v-if="node.is_dir && expandedDirs.has(node.path) && node.children" class="pl-4">
                  <button
                    v-for="child in node.children"
                    :key="child.path"
                    class="w-full flex items-center gap-1.5 px-2 py-1 rounded text-xs text-left hover:bg-surface-800 transition-colors"
                    :class="currentFile?.path === child.path ? 'bg-surface-800 text-accent-400' : 'text-surface-300'"
                    @click="handleFileClick(child)"
                  >
                    <template v-if="child.is_dir">
                      <FolderOpen class="w-3.5 h-3.5 text-yellow-500 shrink-0" />
                    </template>
                    <template v-else>
                      <File class="w-3.5 h-3.5 text-surface-500 shrink-0" />
                    </template>
                    <span class="truncate">{{ child.name }}</span>
                  </button>
                </div>
              </template>
            </div>
          </div>

          <!-- File content -->
          <div class="flex-1 overflow-hidden flex flex-col">
            <div v-if="!currentFile" class="flex-1 flex items-center justify-center text-surface-500">
              <p class="text-sm">Select a file to view its contents</p>
            </div>
            <template v-else>
              <div class="px-4 py-2 border-b border-surface-800 bg-surface-900 text-xs text-surface-400 font-mono">
                {{ currentFile.path }}
                <span class="text-surface-600 ml-2">{{ currentFile.totalLines }} lines</span>
              </div>
              <pre class="flex-1 overflow-auto p-4 text-xs font-mono text-surface-300 bg-surface-950">{{ currentFile.content }}</pre>
            </template>
          </div>
        </div>
      </template>
    </div>
  </div>
</template>
