<script setup lang="ts">
import { computed } from 'vue'
import { useMarkdown } from '@/composables/useMarkdown'

const props = defineProps<{
  content: string
}>()

const { render } = useMarkdown()
const html = computed(() => render(props.content))
</script>

<template>
  <div class="prose prose-invert prose-sm max-w-none" v-html="html" />
</template>

<style scoped>
.prose :deep(pre) {
  background: var(--color-surface-800);
  border: 1px solid var(--color-surface-700);
  border-radius: 0.5rem;
  padding: 1rem;
  overflow-x: auto;
  font-size: 0.8125rem;
}

.prose :deep(code) {
  font-family: var(--font-mono);
  font-size: 0.8125rem;
}

.prose :deep(p code) {
  background: var(--color-surface-800);
  padding: 0.125rem 0.375rem;
  border-radius: 0.25rem;
  font-size: 0.8125rem;
}

.prose :deep(a) {
  color: var(--color-accent-400);
}

.prose :deep(h1, h2, h3, h4) {
  color: var(--color-surface-100);
}

.prose :deep(p) {
  color: var(--color-surface-300);
}

.prose :deep(ul, ol) {
  color: var(--color-surface-300);
}
</style>
