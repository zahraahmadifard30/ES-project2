<script setup lang="ts">
import { computed } from 'vue'

import childrenCover from '@/assets/covers/children.jpg'
import magazineCover from '@/assets/covers/magazine.jpg'
import novelCover from '@/assets/covers/novel.jpg'
import psychologyCover from '@/assets/covers/psychology.jpg'
import scienceCover from '@/assets/covers/science.jpg'
import type { Book, CategoryName } from '@/data/books'

const props = withDefaults(defineProps<{ book: Book; large?: boolean }>(), {
  large: false,
})

/** Deep cover palettes per subject; they read well in both themes. */
const palettes: Record<CategoryName, { from: string; to: string; accent: string }> = {
  'رمان': { from: '#1e3a8a', to: '#0b1220', accent: '#fcd34d' },
  'روانشناسی': { from: '#4c1d95', to: '#1e1b4b', accent: '#f0abfc' },
  'علمی': { from: '#0e7490', to: '#082f49', accent: '#67e8f9' },
  'کودک': { from: '#b45309', to: '#431407', accent: '#fde68a' },
  'مجلات': { from: '#166534', to: '#052e16', accent: '#bbf7d0' },
}

/** Original abstract artwork per subject, generated for this project. */
const artwork: Record<CategoryName, string> = {
  'رمان': novelCover,
  'روانشناسی': psychologyCover,
  'علمی': scienceCover,
  'کودک': childrenCover,
  'مجلات': magazineCover,
}

const patternNames = ['rings', 'shelf', 'grid'] as const

const palette = computed(() => palettes[props.book.category])

/** Deterministic so a book keeps the same artwork across renders. */
const pattern = computed(() => {
  const sum = props.book.id
    .split('')
    .reduce((total, character) => total + character.charCodeAt(0), 0)
  return patternNames[sum % patternNames.length]
})

const coverStyle = computed(() => ({
  backgroundImage:
    `linear-gradient(175deg, rgba(15, 23, 42, 0.05) 0%, rgba(2, 6, 23, 0.55) 58%, rgba(2, 6, 23, 0.88) 100%), ` +
    `url(${artwork[props.book.category]})`,
  backgroundSize: 'cover',
  backgroundPosition: 'center',
  '--cover-accent': palette.value.accent,
}))
</script>

<template>
  <div
    class="cover"
    :class="[`cover-${pattern}`, { 'cover-large': large }]"
    :style="coverStyle"
    aria-hidden="true"
  >
    <span class="cover-spine"></span>
    <span class="cover-glow"></span>
    <span class="cover-category">{{ book.category }}</span>
    <span class="cover-title">{{ book.title }}</span>
    <span class="cover-author">{{ book.author }}</span>
  </div>
</template>
