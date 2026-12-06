<script setup lang="ts">
import { computed, reactive, ref } from 'vue'

import AppFooter from '@/components/layout/AppFooter.vue'
import AppHeader from '@/components/layout/AppHeader.vue'
import FormField from '@/components/ui/FormField.vue'
import {
  validateEmail,
  validateMessage,
  validateName,
  validateSubject,
} from '@/utils/validation'

type FieldName = 'name' | 'email' | 'subject' | 'message'

const channels = [
  { label: 'ایمیل پشتیبانی', value: 'zahraahmadifard30@gmail.com' },
  { label: 'تلفن', value: '۳۲۴۹۰۰۰۰' },
  { label: 'نشانی', value: 'قاین، دانشگاه بزرگمهر قاینات' },
  { label: 'ساعات پاسخ‌گویی', value: 'شنبه تا پنجشنبه، ۹ تا ۱۸' },
]

const values = reactive({ name: '', email: '', subject: '', message: '' })
const touched = reactive({ name: false, email: false, subject: false, message: false })
const submitted = ref(false)
const sent = ref(false)

const errors = computed(() => ({
  name: validateName(values.name),
  email: validateEmail(values.email),
  subject: validateSubject(values.subject),
  message: validateMessage(values.message),
}))

function visibleError(field: FieldName): string {
  if (!touched[field] && !submitted.value) return ''
  return errors.value[field]
}

function handleSubmit() {
  submitted.value = true
  sent.value = false

  if (Object.values(errors.value).some(Boolean)) return

  sent.value = true
  values.name = ''
  values.email = ''
  values.subject = ''
  values.message = ''
  touched.name = false
  touched.email = false
  touched.subject = false
  touched.message = false
}
</script>

<template>
  <div class="app-shell">
    <AppHeader />

    <main class="info-page">
      <section class="info-hero">
        <h1>ارتباط با ما</h1>
        <p>
          پرسشی دربارهٔ یک کتاب، سفارش یا حساب کاربری دارید؟ فرم را پر کنید یا از
          راه‌های تماس زیر با ما در ارتباط باشید. پاسخ‌گویی در ساعات کاری انجام
          می‌شود.
        </p>
      </section>

      <div class="contact-grid">
        <section class="dash-block">
          <h2>فرم ارتباط با ما</h2>

          <form
            class="contact-form"
            aria-label="فرم ارتباط با ما"
            novalidate
            @submit.prevent="handleSubmit"
          >
            <FormField
              v-model="values.name"
              label="نام و نام خانوادگی"
              name="contact-name"
              autocomplete="name"
              placeholder="سارا محمدی"
              :error="visibleError('name')"
              @blur="touched.name = true"
            />

            <FormField
              v-model="values.email"
              label="ایمیل"
              name="contact-email"
              type="email"
              ltr
              autocomplete="email"
              placeholder="example@mail.com"
              :error="visibleError('email')"
              @blur="touched.email = true"
            />

            <FormField
              v-model="values.subject"
              label="موضوع"
              name="contact-subject"
              placeholder="پیگیری سفارش"
              :error="visibleError('subject')"
              @blur="touched.subject = true"
            />

            <div class="field">
              <label for="contact-message">متن پیام</label>
              <textarea
                id="contact-message"
                v-model="values.message"
                name="contact-message"
                class="input textarea"
                :class="{ invalid: Boolean(visibleError('message')) }"
                rows="5"
                placeholder="پیام خود را بنویسید…"
                :aria-invalid="visibleError('message') ? 'true' : 'false'"
                :aria-describedby="visibleError('message') ? 'contact-message-error' : undefined"
                @blur="touched.message = true"
              ></textarea>
              <p
                v-if="visibleError('message')"
                id="contact-message-error"
                class="error"
                role="alert"
              >
                {{ visibleError('message') }}
              </p>
            </div>

            <button type="submit" class="submit">ارسال پیام</button>
          </form>

          <p v-if="sent" class="notice" role="status">
            پیام شما ثبت شد. به‌زودی پاسخ می‌دهیم.
          </p>
        </section>

        <aside class="contact-channels" aria-label="راه‌های تماس">
          <div v-for="channel in channels" :key="channel.label" class="channel">
            <span>{{ channel.label }}</span>
            <strong>{{ channel.value }}</strong>
          </div>
        </aside>
      </div>
    </main>

    <AppFooter />
  </div>
</template>
