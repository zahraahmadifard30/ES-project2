<script setup lang="ts">
import { RouterLink } from 'vue-router'
</script>

<template>
  <footer class="app-footer">
    <div class="footer-grid">
      <div class="footer-col">
        <p class="footer-title">کتابخانه دیجیتال</p>
        <p>
          کتاب‌های متنی فارسی را ببینید، در کتابخانه‌تان نگه دارید و هر جا که
          هستید بخوانید.
        </p>
      </div>

      <nav class="footer-col" aria-label="دسترسی سریع">
        <p class="footer-title">دسترسی سریع</p>
        <RouterLink to="/">خانه</RouterLink>
        <RouterLink to="/search">جست‌وجوی کتاب</RouterLink>
        <RouterLink to="/dashboard">کتابخانه من</RouterLink>
        <RouterLink to="/about">درباره ما</RouterLink>
        <RouterLink to="/contact">ارتباط با ما</RouterLink>
      </nav>

      <div class="footer-col">
        <p class="footer-title">تماس با ما</p>
        <p>ایمیل: zahraahmadifard30@gmail.com</p>
        <p>تلفن: ۳۲۴۹۰۰۰۰</p>
        <p>قاین، دانشگاه بزرگمهر قاینات</p>
        <p>شنبه تا پنجشنبه، ۹ تا ۱۸</p>
      </div>
    </div>

    <p class="footer-copy">© ۱۴۰۵ کتابخانه دیجیتال — همهٔ حقوق محفوظ است.</p>
  </footer>
</template>
