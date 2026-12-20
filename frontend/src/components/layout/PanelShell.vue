<script setup lang="ts">
import { RouterLink } from 'vue-router'

interface PanelItem {
  id: string
  label: string
  icon?: string
  badge?: string | null
  to?: string
}

interface PanelGroup {
  label: string
  items: PanelItem[]
}

defineProps<{
  panelLabel: string
  title: string
  subtitle: string
  navLabel: string
  groups: PanelGroup[]
  active: string
  user: { name: string; role: string; initial: string }
}>()

defineEmits<{ select: [id: string]; logout: [] }>()
</script>

<template>
  <aside class="console-panel" :aria-label="panelLabel">
    <div class="console-brand">
      <span class="console-logo" aria-hidden="true">
        <svg
          width="20"
          height="20"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          stroke-linecap="round"
          stroke-linejoin="round"
        >
          <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20" />
          <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z" />
        </svg>
      </span>
      <div class="console-brand-text">
        <p class="console-title">{{ title }}</p>
        <p class="console-sub">{{ subtitle }}</p>
      </div>
    </div>

    <nav class="console-nav" :aria-label="navLabel">
      <template v-for="group in groups" :key="group.label">
        <p class="console-group">{{ group.label }}</p>

        <template v-for="item in group.items" :key="item.id">
          <RouterLink v-if="item.to" :to="item.to" class="console-item">
            <span v-if="item.icon" class="console-icon" aria-hidden="true">
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="1.8"
                stroke-linecap="round"
                stroke-linejoin="round"
              >
                <path :d="item.icon" />
              </svg>
            </span>
            <span class="console-label">{{ item.label }}</span>
          </RouterLink>

          <button
            v-else
            type="button"
            class="console-item"
            :class="{ 'is-active': active === item.id }"
            :aria-current="active === item.id ? 'page' : undefined"
            @click="$emit('select', item.id)"
          >
            <span v-if="item.icon" class="console-icon" aria-hidden="true">
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="1.8"
                stroke-linecap="round"
                stroke-linejoin="round"
              >
                <path :d="item.icon" />
              </svg>
            </span>
            <span class="console-label">{{ item.label }}</span>
            <span v-if="item.badge" class="console-badge" aria-hidden="true">{{ item.badge }}</span>
          </button>
        </template>
      </template>
    </nav>

    <div class="console-foot">
      <span class="console-avatar" aria-hidden="true">{{ user.initial }}</span>
      <div class="console-me">
        <p class="console-name">{{ user.name }}</p>
        <p class="console-role">{{ user.role }}</p>
      </div>
      <button
        type="button"
        class="console-logout"
        aria-label="خروج از حساب"
        @click="$emit('logout')"
      >
        <svg
          width="18"
          height="18"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="1.8"
          stroke-linecap="round"
          stroke-linejoin="round"
        >
          <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
          <path d="m16 17 5-5-5-5" />
          <path d="M21 12H9" />
        </svg>
      </button>
    </div>
  </aside>
</template>
