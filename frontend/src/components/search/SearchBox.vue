<script setup lang="ts">
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()

const query = ref(typeof route.query.q === 'string' ? route.query.q : '')

watch(
  () => route.query.q,
  (value) => {
    query.value = typeof value === 'string' ? value : ''
  },
)

async function submit() {
  const text = query.value.trim()
  await router.push(text ? { path: '/search', query: { q: text } } : { path: '/search' })
}
</script>

<template>
  <form
    class="search-box"
    role="search"
    aria-label="جستجوی کتاب"
    @submit.prevent="submit"
  >
    <input
      v-model="query"
      class="search-input"
      type="search"
      name="q"
      aria-label="جستجوی کتاب"
      placeholder="نام کتاب، نویسنده یا ناشر"
      autocomplete="off"
    />
    <button type="submit" class="search-submit">جستجو</button>
  </form>
</template>
