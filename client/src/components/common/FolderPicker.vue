<script setup lang="ts">
import { ref, onMounted, watch, nextTick } from 'vue'
import {
  FolderOpen, Folder, ChevronRight, ArrowUp,
  GitBranch, FileCode, BookOpen, Clock, Check,
} from 'lucide-vue-next'
import { projectService } from '@/services/projectService'
import LoadingSpinner from './LoadingSpinner.vue'

const props = defineProps<{
  currentDir: string
}>()

const emit = defineEmits<{
  select: [path: string]
}>()

interface DirEntry {
  name: string
  path: string
  has_git: boolean
  has_claude: boolean
  has_package_json: boolean
}

const browsePath = ref('')
const resolvedPath = ref('')
const parentPath = ref('')
const dirs = ref<DirEntry[]>([])
const recentDirs = ref<string[]>([])
const isLoading = ref(false)
const error = ref<string | null>(null)
const pathInput = ref('')
const showPathInput = ref(false)
const selectedPath = ref('')
const pathInputEl = ref<HTMLInputElement>()

onMounted(async () => {
  // Start from current dir, home dir, or root
  const startDir = props.currentDir || '~'
  await navigateTo(startDir)
  await loadRecent()
})

async function navigateTo(path: string) {
  isLoading.value = true
  error.value = null
  try {
    const res = await projectService.listDirs(path)
    resolvedPath.value = res.path
    parentPath.value = res.parent
    dirs.value = res.dirs
    browsePath.value = res.path
    pathInput.value = res.path
  } catch (e: any) {
    error.value = e.message || 'Failed to browse directory'
  } finally {
    isLoading.value = false
  }
}

async function loadRecent() {
  try {
    const res = await projectService.recentDirectories()
    recentDirs.value = res.directories
  } catch {
    // ignore
  }
}

function goUp() {
  if (parentPath.value && parentPath.value !== resolvedPath.value) {
    navigateTo(parentPath.value)
  }
}

function openDir(dir: DirEntry) {
  navigateTo(dir.path)
}

function selectDir(path: string) {
  selectedPath.value = path
}

function confirmSelection() {
  const target = selectedPath.value || resolvedPath.value
  if (target) {
    emit('select', target)
  }
}

function selectRecent(dir: string) {
  emit('select', dir)
}

async function submitPathInput() {
  const val = pathInput.value.trim()
  if (val) {
    await navigateTo(val)
    showPathInput.value = false
  }
}

async function togglePathInput() {
  showPathInput.value = !showPathInput.value
  if (showPathInput.value) {
    pathInput.value = resolvedPath.value
    await nextTick()
    pathInputEl.value?.focus()
    pathInputEl.value?.select()
  }
}

// Build breadcrumb segments from the resolved path
function breadcrumbs(path: string) {
  if (!path) return []
  const parts = path.split('/').filter(Boolean)
  return parts.map((part, i) => ({
    name: part,
    path: '/' + parts.slice(0, i + 1).join('/'),
  }))
}
</script>

<template>
  <div class="flex flex-col gap-3">
    <!-- Breadcrumb navigation -->
    <div class="flex items-center gap-1 bg-surface-800 rounded-lg px-3 py-2 overflow-x-auto">
      <button
        class="text-xs text-surface-400 hover:text-accent-400 shrink-0"
        @click="navigateTo('/')"
      >/</button>
      <template v-for="(crumb, i) in breadcrumbs(resolvedPath)" :key="crumb.path">
        <ChevronRight class="w-3 h-3 text-surface-600 shrink-0" />
        <button
          class="text-xs hover:text-accent-400 shrink-0 transition-colors"
          :class="i === breadcrumbs(resolvedPath).length - 1 ? 'text-surface-100 font-medium' : 'text-surface-400'"
          @click="navigateTo(crumb.path)"
        >{{ crumb.name }}</button>
      </template>

      <div class="ml-auto flex items-center gap-1 shrink-0">
        <button
          class="p-1 rounded hover:bg-surface-700 text-surface-400 hover:text-surface-200"
          title="Go up"
          :disabled="parentPath === resolvedPath"
          @click="goUp"
        >
          <ArrowUp class="w-3.5 h-3.5" />
        </button>
      </div>
    </div>

    <!-- Manual path input -->
    <div v-if="showPathInput" class="flex gap-2">
      <input
        ref="pathInputEl"
        v-model="pathInput"
        type="text"
        class="flex-1 bg-surface-800 border border-surface-700 rounded-lg px-3 py-1.5 text-sm text-surface-100 focus:outline-none focus:border-accent-500 font-mono"
        placeholder="/path/to/directory"
        @keyup.enter="submitPathInput"
      />
      <button
        class="px-3 py-1.5 text-xs rounded-lg bg-accent-500 text-white hover:bg-accent-600"
        @click="submitPathInput"
      >Go</button>
    </div>
    <button
      v-else
      class="text-xs text-surface-500 hover:text-accent-400 text-left transition-colors"
      @click="togglePathInput"
    >Type a path manually...</button>

    <!-- Error -->
    <div v-if="error" class="text-xs text-error-500 bg-error-500/10 rounded-lg px-3 py-2">
      {{ error }}
    </div>

    <!-- Directory list -->
    <div class="border border-surface-700 rounded-lg overflow-hidden">
      <div v-if="isLoading" class="flex items-center justify-center py-8">
        <LoadingSpinner size="md" />
      </div>

      <div v-else-if="dirs.length === 0" class="text-center py-6 text-surface-500 text-sm">
        No subdirectories
      </div>

      <div v-else class="max-h-64 overflow-y-auto divide-y divide-surface-800">
        <button
          v-for="dir in dirs"
          :key="dir.path"
          class="w-full flex items-center gap-2 px-3 py-2 text-left text-sm hover:bg-surface-800 transition-colors group"
          :class="selectedPath === dir.path ? 'bg-accent-500/10 text-accent-400' : 'text-surface-300'"
          @click="selectDir(dir.path)"
          @dblclick="openDir(dir)"
        >
          <component
            :is="dir.has_git || dir.has_package_json || dir.has_claude ? FolderOpen : Folder"
            class="w-4 h-4 shrink-0"
            :class="dir.has_git || dir.has_package_json || dir.has_claude ? 'text-yellow-500' : 'text-surface-500'"
          />
          <span class="flex-1 truncate">{{ dir.name }}</span>

          <!-- Project markers -->
          <GitBranch v-if="dir.has_git" class="w-3 h-3 text-success-500 shrink-0" title="Git repository" />
          <BookOpen v-if="dir.has_claude" class="w-3 h-3 text-accent-400 shrink-0" title="Has CLAUDE.md" />
          <FileCode v-if="dir.has_package_json" class="w-3 h-3 text-warning-500 shrink-0" title="Has package.json" />

          <ChevronRight class="w-3 h-3 text-surface-600 shrink-0 opacity-0 group-hover:opacity-100 transition-opacity" />
        </button>
      </div>
    </div>

    <!-- Hint -->
    <p class="text-xs text-surface-600">Click to select, double-click to open</p>

    <!-- Recent directories -->
    <div v-if="recentDirs.length > 0">
      <div class="flex items-center gap-1.5 mb-2">
        <Clock class="w-3 h-3 text-surface-500" />
        <span class="text-xs text-surface-500 font-medium">Recent</span>
      </div>
      <div class="flex flex-wrap gap-1.5">
        <button
          v-for="dir in recentDirs.slice(0, 5)"
          :key="dir"
          class="px-2 py-1 text-xs rounded-md bg-surface-800 text-surface-400 hover:text-accent-400 hover:bg-surface-700 transition-colors truncate max-w-48"
          :title="dir"
          @click="selectRecent(dir)"
        >{{ dir.split('/').pop() || dir }}</button>
      </div>
    </div>

    <!-- Select button -->
    <div class="flex justify-end gap-2 pt-1">
      <button
        class="px-3 py-1.5 text-xs rounded-lg text-surface-400 hover:text-surface-200 hover:bg-surface-800 transition-colors"
        @click="confirmSelection"
        :disabled="!resolvedPath"
      >
        Use current folder
      </button>
      <button
        class="flex items-center gap-1.5 px-4 py-1.5 text-sm rounded-lg font-medium transition-colors disabled:opacity-50"
        :class="selectedPath
          ? 'bg-accent-500 text-white hover:bg-accent-600'
          : 'bg-surface-700 text-surface-400'"
        :disabled="!selectedPath"
        @click="confirmSelection"
      >
        <Check class="w-3.5 h-3.5" />
        Select
      </button>
    </div>
  </div>
</template>
