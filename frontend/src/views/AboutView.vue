<script setup lang="ts">
import { RouterLink } from 'vue-router'

import AppFooter from '@/components/layout/AppFooter.vue'
import AppHeader from '@/components/layout/AppHeader.vue'

const values = [
  {
    title: 'دسترسی همیشگی',
    text: 'کتابی که می‌خرید در کتابخانه‌تان می‌ماند و روی هر دستگاهی باز می‌شود؛ بدون قفل و بدون تاریخ انقضا.',
  },
  {
    title: 'کاتالوگ گزیده',
    text: 'فقط کتاب‌های متنی، همراه با معرفی، فهرست مطالب و نمونهٔ خواندنی تا پیش از خرید بدانید چه می‌خوانید.',
  },
  {
    title: 'قیمت روشن',
    text: 'قیمت نهایی با تخفیف، پیش از پرداخت و بدون هزینهٔ پنهان؛ کتاب‌های رایگان هم مشخص هستند.',
  },
]

const stats = [
  { value: '۱۲٬۰۰۰', label: 'عنوان کتاب' },
  { value: '۴۸٬۰۰۰', label: 'خواننده' },
  { value: '۳۲۰', label: 'ناشر همکار' },
  { value: '۹۸٪', label: 'رضایت کاربران' },
]
</script>

<template>
  <div class="app-shell">
    <AppHeader />

    <main class="info-page">
      <section class="info-hero">
        <h1>درباره ما</h1>
        <p>
          کتابخانه دیجیتال خانهٔ کتاب‌های متنی فارسی است؛ جایی برای پیدا کردن،
          خواندن و نگه‌داشتن کتاب‌هایی که دوست دارید — ساده، سریع و بدون شلوغی.
        </p>
        <div class="info-actions">
          <RouterLink to="/search" class="btn-primary">گشتن در کتابخانه</RouterLink>
          <RouterLink to="/contact" class="btn-outline">ارتباط با ما</RouterLink>
        </div>
      </section>

      <section class="info-section">
        <h2>ما کی هستیم؟</h2>
        <p>
          ما گروهی از خوانندگان و برنامه‌نویسان هستیم که از سختی پیدا کردن کتاب
          خوب فارسی خسته شده بودند. کتابخانه دیجیتال با یک هدف ساخته شد: یک
          قفسهٔ مرتب و قابل جست‌وجو از کتاب‌های متنی، با اطلاعات کامل هر کتاب
          پیش از خرید.
        </p>
        <p>
          هر کتاب با اجازهٔ ناشر منتشر می‌شود. درآمد فروش به نویسنده و ناشر
          می‌رسد و خواننده هم کتابش را برای همیشه در کتابخانهٔ خودش دارد.
        </p>
      </section>

      <section class="info-section">
        <h2>ارزش‌های ما</h2>
        <div class="info-grid">
          <article v-for="value in values" :key="value.title" class="info-card">
            <h3>{{ value.title }}</h3>
            <p>{{ value.text }}</p>
          </article>
        </div>
      </section>

      <section class="info-section">
        <h2>کتابخانه دیجیتال در یک نگاه</h2>
        <ul class="stat-strip" role="list">
          <li v-for="stat in stats" :key="stat.label" role="listitem">
            <strong>{{ stat.value }}</strong>
            <span>{{ stat.label }}</span>
          </li>
        </ul>
      </section>
    </main>

    <AppFooter />
  </div>
</template>
