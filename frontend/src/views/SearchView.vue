<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { fetchBooks, type ApiBook } from '@/api/catalog'
import BookCard from '@/components/book/BookCard.vue'
import AppFooter from '@/components/layout/AppFooter.vue'
import AppHeader from '@/components/layout/AppHeader.vue'
import { books, categories } from '@/data/books'
import { formatNumber } from '@/utils/format'
import { searchBooks, type CategoryFilter, type PriceFilter } from '@/utils/search'

type FilterKey = 'price' | 'category'

const route = useRoute()
const router = useRouter()

function param(value: unknown): string {
  return typeof value === 'string' ? value : ''
}

const query = computed(() => param(route.query.q))
const price = computed(() => param(route.query.price) || 'all')
const category = computed(() => param(route.query.category) || 'all')

const localMatches = (): ApiBook[] =>
  searchBooks(books, {
    query: query.value,
    price: price.value as PriceFilter,
    category: category.value as CategoryFilter,
  })

const results = ref<ApiBook[]>(localMatches())
const total = ref(results.value.length)
const isLoading = ref(false)

const countLabel = computed(() => `${formatNumber(total.value)} کتاب یافت شد`)

async function load() {
  isLoading.value = true
  try {
    const page = await fetchBooks({
      query: query.value,
      price: price.value,
      category: category.value,
      pageSize: 24,
    })
    results.value = page.items
    total.value = page.total
  } finally {
    isLoading.value = false
  }
}

onMounted(load)
watch([query, price, category], load)

function setFilter(key: FilterKey, value: string) {
  const next: Record<string, string> = {}
  for (const [name, raw] of Object.entries(route.query)) {
    if (typeof raw === 'string' && raw) next[name] = raw
  }
  if (value === 'all' || value === '') delete next[key]
  else next[key] = value
  void router.replace({ path: '/search', query: next })
}

function onSelectChange(key: FilterKey, event: Event) {
  setFilter(key, (event.target as HTMLSelectElement).value)
}
</script>

<template>
  <div class="app-shell">
    <AppHeader />

    <main class="search-page">
      <h1>جستجوی کتاب</h1>

      <div class="filters">
        <div class="filter">
          <label for="filter-price">قیمت</label>
          <select id="filter-price" :value="price" @change="onSelectChange('price', $event)">
            <option value="all">همه</option>
            <option value="free">رایگان</option>
            <option value="paid">پولی</option>
          </select>
        </div>

        <div class="filter">
          <label for="filter-category">موضوع</label>
          <select
            id="filter-category"
            :value="category"
            @change="onSelectChange('category', $event)"
          >
            <option value="all">همه</option>
            <option v-for="name in categories" :key="name" :value="name">{{ name }}</option>
          </select>
        </div>
      </div>

      <p class="result-count" aria-live="polite">
        {{ isLoading ? 'در حال جستجو…' : countLabel }}
      </p>

      <div v-if="results.length" class="book-grid">
        <BookCard v-for="book in results" :key="book.id" :book="book" />
      </div>

      <p v-else-if="!isLoading" class="empty-state">کتابی با این مشخصات پیدا نشد.</p>
    </main>

    <AppFooter />
  </div>
</template>
