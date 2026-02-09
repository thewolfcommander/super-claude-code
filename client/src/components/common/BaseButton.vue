<script setup lang="ts">
defineProps<{
  variant?: 'primary' | 'secondary' | 'danger' | 'ghost'
  size?: 'sm' | 'md' | 'lg'
  disabled?: boolean
  loading?: boolean
}>()
</script>

<template>
  <button
    :disabled="disabled || loading"
    class="inline-flex items-center justify-center gap-2 rounded-lg font-medium transition-colors focus:outline-none focus:ring-2 focus:ring-accent-500/50 disabled:opacity-50 disabled:cursor-not-allowed"
    :class="[
      {
        primary: 'bg-accent-500 text-white hover:bg-accent-600',
        secondary: 'bg-surface-700 text-surface-200 hover:bg-surface-600',
        danger: 'bg-error-500 text-white hover:bg-red-600',
        ghost: 'text-surface-400 hover:text-surface-200 hover:bg-surface-800',
      }[variant || 'primary'],
      {
        sm: 'px-2.5 py-1.5 text-xs',
        md: 'px-4 py-2 text-sm',
        lg: 'px-5 py-2.5 text-base',
      }[size || 'md'],
    ]"
  >
    <svg
      v-if="loading"
      class="animate-spin w-4 h-4"
      viewBox="0 0 24 24"
      fill="none"
    >
      <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" />
      <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
    </svg>
    <slot />
  </button>
</template>
