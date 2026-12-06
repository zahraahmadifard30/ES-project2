<script setup lang="ts">
import { computed, ref } from 'vue'
import { RouterLink } from 'vue-router'

import BookCover from '@/components/book/BookCover.vue'
import type { Book } from '@/data/books'
import { reviewsFor } from '@/data/reviews'
import { finalPrice, formatDecimal, formatNumber, formatPrice } from '@/utils/format'

const props = withDefaults(
  defineProps<{
    book: Book
    isAuthenticated?: boolean
    owned?: boolean
    favorite?: boolean
    busy?: boolean
    buyError?: string
  }>(),
  { isAuthenticated: false, owned: false, favorite: false, busy: false, buyError: '' },
)

const emit = defineEmits<{ buy: []; toggleFavorite: [] }>()

const showSample = ref(false)

const reviews = computed(() => reviewsFor(props.book.id))
const priceLabel = computed(() => formatPrice(finalPrice(props.book)))
const originalPriceLabel = computed(() => formatPrice(props.book.price))
const discountLabel = computed(() =>
  props.book.discountPercent
    ? `${formatNumber(props.book.discountPercent)}٪ تخفیف`
    : '',
)
const ratingLabel = computed(() => `${formatDecimal(props.book.rating)} از ۵`)
const ratingCountLabel = computed(
  () => `(${formatNumber(props.book.ratingCount)} امتیاز)`,
)
const stars = computed(() => {
  const filled = Math.round(props.book.rating)
  return `${'★'.repeat(filled)}${'☆'.repeat(5 - filled)}`
})
</script>

<template>
  <nav class="breadcrumb" aria-label="مسیر صفحه">
    <RouterLink to="/">خانه</RouterLink>
    <span aria-hidden="true">/</span>
    <RouterLink :to="{ path: '/search', query: { category: book.category } }">
      {{ book.category }}
    </RouterLink>
    <span aria-hidden="true">/</span>
    <span>{{ book.title }}</span>
  </nav>

  <article class="book-detail">
    <BookCover :book="book" large />

    <div class="detail-info">
      <div v-if="book.discountPercent" class="book-badges">
        <span class="book-off">{{ discountLabel }}</span>
      </div>

      <h1>{{ book.title }}</h1>
      <p class="detail-author">نویسنده: {{ book.author }}</p>
      <p v-if="book.translator" class="detail-meta">مترجم: {{ book.translator }}</p>
      <p class="detail-meta">ناشر: {{ book.publisher }}</p>

      <p class="detail-rating">
        <span class="stars" aria-hidden="true">{{ stars }}</span>
        <span>{{ ratingLabel }}</span>
        <span class="rating-count">{{ ratingCountLabel }}</span>
      </p>

      <div class="detail-price">
        <span class="price">{{ priceLabel }}</span>
        <span v-if="book.discountPercent" class="price-old">{{ originalPriceLabel }}</span>
      </div>

      <div class="detail-actions">
        <RouterLink v-if="owned" :to="`/read/${book.id}`" class="btn-primary">
          خواندن کتاب
        </RouterLink>
        <button
          v-else-if="isAuthenticated"
          type="button"
          class="btn-primary"
          :disabled="busy"
          @click="emit('buy')"
        >
          {{ busy ? 'در حال خرید…' : 'خرید با کیف پول' }}
        </button>
        <RouterLink
          v-else
          :to="{ path: '/login', query: { redirect: `/books/${book.id}` } }"
          class="btn-primary"
        >
          ورود برای خرید
        </RouterLink>

        <button
          type="button"
          class="btn-outline"
          :aria-pressed="favorite ? 'true' : 'false'"
          @click="emit('toggleFavorite')"
        >
          {{ favorite ? 'حذف از علاقه‌مندی‌ها' : 'افزودن به علاقه‌مندی‌ها' }}
        </button>

        <button
          type="button"
          class="btn-outline"
          :aria-expanded="showSample ? 'true' : 'false'"
          @click="showSample = !showSample"
        >
          نمونه
        </button>
      </div>

      <p v-if="buyError" class="form-error" role="alert">{{ buyError }}</p>

      <section v-if="showSample" class="sample-panel">
        <h2>نمونه کتاب</h2>
        <p>{{ book.sample }}</p>
      </section>
    </div>
  </article>

  <section class="detail-section">
    <h2>معرفی</h2>
    <p>{{ book.description }}</p>
  </section>

  <section class="detail-section">
    <h2>فهرست مطالب</h2>
    <ol>
      <li v-for="(item, index) in book.toc" :key="index">{{ item }}</li>
    </ol>
  </section>

  <section class="detail-section">
    <h2>نظرات کاربران</h2>
    <ul v-if="reviews.length" class="review-list">
      <li v-for="review in reviews" :key="review.id" class="review">
        <div class="review-head">
          <span class="review-author">{{ review.author }}</span>
          <span class="review-rating">{{ formatDecimal(review.rating) }} از ۵</span>
          <span class="review-date">{{ review.date }}</span>
        </div>
        <p>{{ review.text }}</p>
      </li>
    </ul>
    <p v-else class="empty-state">هنوز نظری برای این کتاب ثبت نشده است.</p>
  </section>
</template>
