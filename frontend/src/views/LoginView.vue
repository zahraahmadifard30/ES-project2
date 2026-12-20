<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'

import AuthShell from '@/components/layout/AuthShell.vue'
import FormField from '@/components/ui/FormField.vue'
import { useAuthStore } from '@/stores/auth'
import { validateEmail, validateRequired } from '@/utils/validation'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()

const values = reactive({ email: '', password: '' })
const touched = reactive({ email: false, password: false })
const submitted = ref(false)
const notice = ref('')

const errors = computed(() => ({
  email: validateEmail(values.email),
  password: validateRequired(values.password),
}))

function visibleError(field: 'email' | 'password'): string {
  if (!touched[field] && !submitted.value) return ''
  return errors.value[field]
}

function redirectTarget(): string {
  const target = route.query.redirect
  if (typeof target === 'string' && target.startsWith('/')) return target
  // Each role lands in its own panel (FEAT-026).
  return auth.isAdmin ? '/admin' : '/dashboard'
}

async function handleSubmit() {
  submitted.value = true
  notice.value = ''

  if (errors.value.email || errors.value.password) return

  const result = await auth.login(values.email.trim(), values.password)
  if (!result.ok) return

  notice.value = 'ورود موفقیت‌آمیز بود.'
  await router.push(redirectTarget())
}
</script>

<template>
  <AuthShell title="ورود به حساب" subtitle="برای دسترسی به کتابخانه وارد شوید">
    <form class="login-form" aria-label="فرم ورود" novalidate @submit.prevent="handleSubmit">
      <FormField
        v-model="values.email"
        label="ایمیل"
        name="email"
        type="email"
        ltr
        autocomplete="email"
        placeholder="example@mail.com"
        :error="visibleError('email')"
        @blur="touched.email = true"
      />

      <FormField
        v-model="values.password"
        label="رمز عبور"
        name="password"
        type="password"
        autocomplete="current-password"
        placeholder="••••••••"
        :error="visibleError('password')"
        @blur="touched.password = true"
      />

      <button type="submit" class="submit" :disabled="auth.isLoading">
        {{ auth.isLoading ? 'در حال ورود…' : 'ورود' }}
      </button>

      <p v-if="auth.error" class="form-error" role="alert">{{ auth.error }}</p>
    </form>

    <p class="demo-hint">
      حساب نمونه: <span dir="ltr">sara@example.com</span> / <span dir="ltr">password123</span>
    </p>

    <p v-if="notice" class="notice" role="status" aria-live="polite">{{ notice }}</p>

    <template #footer>
      حساب کاربری ندارید؟
      <RouterLink to="/register" class="link">ثبت‌نام کنید</RouterLink>
    </template>
  </AuthShell>
</template>
