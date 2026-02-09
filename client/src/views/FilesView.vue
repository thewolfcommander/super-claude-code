<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import { FolderOpen, File, ChevronRight, ChevronDown } from 'lucide-vue-next'
import { useFileExplorer, type FileNode } from '@/composables/useFileExplorer'
import { useProjectStore } from '@/stores/project'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'

const projectStore = useProjectStore()
const { tree, currentFile, isLoading, error, browse, readFile } = useFileExplorer()

const expandedDirs = ref<Set<string>>(new Set())

onMounted(() => {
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
  <div class="h-full flex">
    <!-- File tree -->
    <div class="w-72 border-r border-surface-800 overflow-y-auto p-3 shrink-0">
      <h3 class="text-sm font-medium text-surface-300 mb-3 px-2">Files</h3>

      <div v-if="!projectStore.projectDir" class="text-center py-8 text-surface-500 text-sm">
        Set a project directory first
      </div>

      <LoadingSpinner v-else-if="isLoading && tree.length === 0" size="md" />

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
