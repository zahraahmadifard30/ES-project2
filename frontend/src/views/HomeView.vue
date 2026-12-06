<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'

import heroImage from '@/assets/hero-library.jpg'
import { fetchBooks, fetchHomeSections, type ApiBook, type HomeSection } from '@/api/catalog'
import BookSection from '@/components/book/BookSection.vue'
import AppFooter from '@/components/layout/AppFooter.vue'
import AppHeader from '@/components/layout/AppHeader.vue'
import { books, homeSections } from '@/data/books'
import { formatNumber } from '@/utils/format'

const sections = ref<HomeSection[]>(homeSections)
const catalog = ref<ApiBook[]>(books)
const total = ref(books.length)

const heroStats = computed(() => [
  { value: formatNumber(total.value), label: 'کتاب در کاتالوگ' },
  {
    value: formatNumber(
      sections.value.find((section) => section.id === 'discounted')?.books.length ?? 0,
    ),
    label: 'کتاب با تخفیف',
  },
  {
    value: formatNumber(
      sections.value.find((section) => section.id === 'offers')?.books.length ?? 0,
    ),
    label: 'پیشنهاد ویژه',
  },
])

onMounted(async () => {
  const [sectionData, firstPage] = await Promise.all([
    fetchHomeSections(),
    fetchBooks({ pageSize: 50 }),
  ])

  // The public grid grows with the catalog; the API caps a page at 50 rows.
  let items = firstPage.items
  if (firstPage.total > items.length) {
    const secondPage = await fetchBooks({ pageSize: 50, page: 2 })
    items = [...items, ...secondPage.items]
  }

  sections.value = sectionData
  catalog.value = items
  total.value = firstPage.total
})
</script>

<template>
  <div class="app-shell">
    <AppHeader />

    <main class="home">
      <section class="hero">
        <div class="hero-copy">
          <p class="hero-eyebrow">خانهٔ کتاب‌های متنی فارسی</p>
          <h1>خانهٔ کتابخانه دیجیتال</h1>
          <p class="hero-lead">
            کتاب‌های متنی فارسی را ببینید، انتخاب کنید و در کتابخانه خود بخوانید.
          </p>

          <div class="hero-actions">
            <RouterLink to="/search" class="btn-primary">گشتن در کتابخانه</RouterLink>
            <RouterLink to="/dashboard" class="btn-outline">کتابخانه من</RouterLink>
          </div>

          <ul class="hero-stats">
            <li v-for="stat in heroStats" :key="stat.label">
              <strong>{{ stat.value }}</strong>
              <span>{{ stat.label }}</span>
            </li>
          </ul>
        </div>

        <img class="hero-art" :src="heroImage" alt="قفسهٔ کتاب و گوشه‌ای برای مطالعه" />
      </section>

      <BookSection
        v-for="section in sections"
        :key="section.id"
        :title="section.title"
        :books="section.books.slice(0, 8)"
      />

      <BookSection v-if="catalog.length" title="همهٔ کتاب‌ها" :books="catalog" />
    </main>

    <AppFooter />
  </div>
</template>
