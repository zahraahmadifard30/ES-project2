<script setup lang="ts">
import BookCard from '@/components/book/BookCard.vue'
import type { Book } from '@/data/books'

defineProps<{
  title: string
  books: Book[]
}>()
</script>

<template>
  <section v-if="books.length" class="home-section">
    <h2>{{ title }}</h2>
    <div class="book-grid">
      <BookCard v-for="book in books" :key="book.id" :book="book" />
    </div>
  </section>
</template>
