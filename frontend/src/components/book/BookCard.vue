<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink } from 'vue-router'

import BookCover from '@/components/book/BookCover.vue'
import type { Book } from '@/data/books'
import { finalPrice, formatNumber, formatPrice } from '@/utils/format'

const props = defineProps<{ book: Book }>()

const isFree = computed(() => props.book.price === 0)
const priceLabel = computed(() => formatPrice(finalPrice(props.book)))
const originalPriceLabel = computed(() => formatPrice(props.book.price))
const discountLabel = computed(() =>
  props.book.discountPercent ? `${formatNumber(props.book.discountPercent)}٪ تخفیف` : '',
)
</script>

<template>
  <RouterLink :to="`/books/${book.id}`" class="book-card">
    <BookCover :book="book" />

    <div class="book-body">
      <div v-if="book.discountPercent" class="book-badges">
        <span class="book-off">{{ discountLabel }}</span>
      </div>

      <h3 class="book-title">{{ book.title }}</h3>
      <p class="book-author">{{ book.author }}</p>

      <p class="book-price">
        <span v-if="isFree" class="free">رایگان</span>
        <template v-else>
          <span class="price">{{ priceLabel }}</span>
          <span v-if="book.discountPercent" class="price-old">{{ originalPriceLabel }}</span>
        </template>
      </p>
    </div>
  </RouterLink>
</template>
