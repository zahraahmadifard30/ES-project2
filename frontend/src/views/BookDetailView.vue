<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'

import { addFavorite, purchase, removeFavorite } from '@/api/account'
import { fetchBook, type ApiBook } from '@/api/catalog'
import { ApiError } from '@/api/client'
import BookDetailContent from '@/components/book/BookDetailContent.vue'
import AppFooter from '@/components/layout/AppFooter.vue'
import AppHeader from '@/components/layout/AppHeader.vue'
import { getBook } from '@/data/books'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const bookId = computed(() => String(route.params.id))
// The bundled catalog paints immediately; the API answer replaces it.
const book = ref<ApiBook | undefined>(getBook(bookId.value))
const busy = ref(false)
const buyError = ref('')

async function load() {
  const found = await fetchBook(bookId.value)
  book.value = found ?? undefined
}

onMounted(load)

function messageOf(cause: unknown, fallback: string): string {
  return cause instanceof ApiError ? cause.message : fallback
}

async function buy() {
  const current = book.value
  if (!current) return
  busy.value = true
  buyError.value = ''
  try {
    await purchase([current.id])
    book.value = { ...current, isOwned: true }
    await router.push(`/read/${current.id}`)
  } catch (cause) {
    buyError.value = messageOf(cause, 'خرید انجام نشد. دوباره تلاش کنید.')
  } finally {
    busy.value = false
  }
}

async function toggleFavorite() {
  const current = book.value
  if (!current) return
  if (!auth.isAuthenticated) {
    await router.push({ path: '/login', query: { redirect: `/books/${current.id}` } })
    return
  }
  buyError.value = ''
  try {
    if (current.isFavorite) {
      await removeFavorite(current.id)
      book.value = { ...current, isFavorite: false }
    } else {
      await addFavorite(current.id)
      book.value = { ...current, isFavorite: true }
    }
  } catch (cause) {
    buyError.value = messageOf(cause, 'تغییر علاقه‌مندی انجام نشد.')
  }
}
</script>

<template>
  <div class="app-shell">
    <AppHeader />

    <main class="detail-page">
      <BookDetailContent
        v-if="book"
        :book="book"
        :is-authenticated="auth.isAuthenticated"
        :owned="Boolean(book.isOwned)"
        :favorite="Boolean(book.isFavorite)"
        :busy="busy"
        :buy-error="buyError"
        @buy="buy"
        @toggle-favorite="toggleFavorite"
      />

      <div v-else class="not-found">
        <h1>کتاب پیدا نشد.</h1>
        <p>کتابی با شناسهٔ «{{ route.params.id }}» وجود ندارد.</p>
        <RouterLink to="/" class="link">بازگشت به صفحه اصلی</RouterLink>
      </div>
    </main>

    <AppFooter />
  </div>
</template>
