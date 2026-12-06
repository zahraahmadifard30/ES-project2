<script setup lang="ts">
import { computed, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'

import SearchBox from '@/components/search/SearchBox.vue'
import ThemeToggle from '@/components/ui/ThemeToggle.vue'
import { categories } from '@/data/books'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()

const menuOpen = ref(false)

const displayName = computed(() => auth.user?.fullName ?? auth.user?.email ?? '')

function closeMenu() {
  menuOpen.value = false
}

async function signOut() {
  auth.logout()
  closeMenu()
  await router.push('/')
}
</script>

<template>
  <header class="app-header">
    <RouterLink to="/" class="brand" aria-label="کتابخانه دیجیتال">
      <span class="brand-icon" aria-hidden="true">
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
          <path d="M12 7v14" />
          <path d="M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z" />
        </svg>
      </span>
      کتابخانه دیجیتال
    </RouterLink>

    <nav class="site-nav" aria-label="منوی اصلی">
      <RouterLink to="/" class="nav-link">خانه</RouterLink>

      <div class="nav-dropdown">
        <button
          type="button"
          class="nav-link"
          aria-controls="category-menu"
          :aria-expanded="menuOpen ? 'true' : 'false'"
          @click="menuOpen = !menuOpen"
        >
          دسته‌بندی‌ها
        </button>

        <ul v-if="menuOpen" id="category-menu" class="nav-menu">
          <li v-for="category in categories" :key="category">
            <RouterLink
              :to="{ path: '/search', query: { category } }"
              @click="closeMenu"
            >
              {{ category }}
            </RouterLink>
          </li>
          <li>
            <RouterLink to="/search" @click="closeMenu">همه کتاب‌ها</RouterLink>
          </li>
        </ul>
      </div>

      <RouterLink to="/about" class="nav-link">درباره ما</RouterLink>
      <RouterLink to="/contact" class="nav-link">ارتباط با ما</RouterLink>
    </nav>

    <SearchBox />

    <nav class="app-nav" aria-label="حساب کاربری">
      <ThemeToggle />
      <RouterLink v-if="auth.isAdmin" to="/admin" class="btn-outline">مدیریت</RouterLink>
      <RouterLink to="/dashboard" class="btn-outline">پنل من</RouterLink>

      <template v-if="auth.isAuthenticated">
        <span class="header-user">{{ displayName }}</span>
        <button type="button" class="btn-outline" @click="signOut">خروج</button>
      </template>
      <RouterLink v-else to="/login" class="btn-outline">ورود</RouterLink>
    </nav>
  </header>
</template>
