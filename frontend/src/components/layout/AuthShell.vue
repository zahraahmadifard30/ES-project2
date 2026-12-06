<script setup lang="ts">
import { RouterLink } from 'vue-router'

import ThemeToggle from '@/components/ui/ThemeToggle.vue'

defineProps<{
  title: string
  subtitle: string
}>()
</script>

<template>
  <div class="page">
    <ThemeToggle floating />

    <div class="card">
      <RouterLink to="/" class="brand" aria-label="کتابخانه دیجیتال">
        <span class="brand-icon" aria-hidden="true">
          <svg
            width="22"
            height="22"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
          >
            <path d="M12 7v14" />
            <path d="M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z" />
          </svg>
        </span>
        کتابخانه دیجیتال
      </RouterLink>

      <div class="head">
        <h1>{{ title }}</h1>
        <p class="sub">{{ subtitle }}</p>
      </div>

      <slot />

      <p class="footer">
        <slot name="footer" />
      </p>
    </div>
  </div>
</template>
