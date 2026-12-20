<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { RouterLink, useRoute } from 'vue-router'

import { fetchBookContent, saveProgress } from '@/api/account'
import { ApiError } from '@/api/client'
import type { BookContent } from '@/api/account'
import AppFooter from '@/components/layout/AppFooter.vue'
import AppHeader from '@/components/layout/AppHeader.vue'
import { formatNumber } from '@/utils/format'

const route = useRoute()
const bookId = computed(() => String(route.params.id))

const content = ref<BookContent | null>(null)
const isLoading = ref(true)
const error = ref('')
const notice = ref('')
const progress = ref(0)
const savedProgress = ref(0)

const fontSizes = [
  { label: 'کوچک', value: 16 },
  { label: 'متوسط', value: 19 },
  { label: 'بزرگ', value: 22 },
]
const fontSize = ref(19)
const lineHeight = ref(2)

const paragraphs = computed(() =>
  (content.value?.content ?? '')
    .split(/\n{2,}/)
    .map((part) => part.trim())
    .filter(Boolean),
)

const readingStyle = computed(() => ({
  fontSize: `${fontSize.value}px`,
  lineHeight: String(lineHeight.value),
}))

const progressLabel = computed(() => `${formatNumber(progress.value)}٪`)

async function load() {
  isLoading.value = true
  error.value = ''
  try {
    const payload = await fetchBookContent(bookId.value)
    content.value = payload
    progress.value = payload.progress
    savedProgress.value = payload.progress
  } catch (cause) {
    error.value =
      cause instanceof ApiError
        ? cause.message
        : 'متن کتاب در دسترس نیست. دوباره تلاش کنید.'
  } finally {
    isLoading.value = false
  }
}

async function persistProgress() {
  if (!content.value || progress.value === savedProgress.value) return
  try {
    await saveProgress(content.value.bookId, progress.value)
    savedProgress.value = progress.value
    notice.value = 'پیشرفت مطالعه ذخیره شد.'
  } catch {
    notice.value = 'ذخیرهٔ پیشرفت انجام نشد.'
  }
}

onMounted(load)
onBeforeUnmount(() => {
  void persistProgress()
})
</script>

<template>
  <div class="app-shell">
    <AppHeader />

    <main class="reader-page">
      <nav class="breadcrumb" aria-label="مسیر صفحه">
        <RouterLink to="/dashboard">کتابخانه من</RouterLink>
        <span aria-hidden="true">/</span>
        <RouterLink :to="`/books/${bookId}`">{{ content?.title ?? 'کتاب' }}</RouterLink>
        <span aria-hidden="true">/</span>
        <span>مطالعه</span>
      </nav>

      <p v-if="isLoading" class="dash-note">در حال باز کردن کتاب…</p>

      <div v-else-if="error" class="not-found">
        <h1>امکان خواندن این کتاب نیست.</h1>
        <p>{{ error }}</p>
        <RouterLink to="/dashboard" class="link">بازگشت به کتابخانه</RouterLink>
      </div>

      <template v-else-if="content">
        <div class="reader-toolbar" aria-label="تنظیمات خواندن">
          <div class="reader-group">
            <span>اندازهٔ متن</span>
            <button
              v-for="size in fontSizes"
              :key="size.value"
              type="button"
              class="chip"
              :aria-pressed="fontSize === size.value ? 'true' : 'false'"
              @click="fontSize = size.value"
            >
              {{ size.label }}
            </button>
          </div>

          <div class="reader-group">
            <label for="reader-line-height">فاصلهٔ خطوط</label>
            <input
              id="reader-line-height"
              v-model.number="lineHeight"
              type="range"
              min="1.5"
              max="2.6"
              step="0.1"
            />
          </div>

          <div class="reader-group">
            <label for="reader-progress">پیشرفت</label>
            <input
              id="reader-progress"
              v-model.number="progress"
              type="range"
              min="0"
              max="100"
              step="1"
            />
            <span class="reader-progress-label">{{ progressLabel }}</span>
            <button type="button" class="btn-outline" @click="persistProgress">
              ذخیرهٔ پیشرفت
            </button>
          </div>
        </div>

        <p v-if="notice" class="notice" role="status" aria-live="polite">{{ notice }}</p>

        <article class="reader-content" :style="readingStyle">
          <h1>{{ content.title }}</h1>
          <p v-for="(paragraph, index) in paragraphs" :key="index">{{ paragraph }}</p>
        </article>
      </template>
    </main>

    <AppFooter />
  </div>
</template>
