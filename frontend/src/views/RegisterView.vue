<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'

import AuthShell from '@/components/layout/AuthShell.vue'
import FormField from '@/components/ui/FormField.vue'
import { useAuthStore } from '@/stores/auth'
import { validateEmail, validateName, validateRequired } from '@/utils/validation'

const router = useRouter()
const auth = useAuthStore()

const values = reactive({ fullName: '', email: '', password: '', confirm: '' })
const touched = reactive({ fullName: false, email: false, password: false, confirm: false })
const submitted = ref(false)

const errors = computed(() => ({
  fullName: validateName(values.fullName),
  email: validateEmail(values.email),
  password:
    values.password.length < 8
      ? 'رمز عبور باید حداقل ۸ کاراکتر باشد.'
      : validateRequired(values.password),
  confirm: values.confirm !== values.password ? 'تکرار رمز عبور یکسان نیست.' : '',
}))

type Field = keyof typeof values

function visibleError(field: Field): string {
  if (!touched[field] && !submitted.value) return ''
  return errors.value[field]
}

async function handleSubmit() {
  submitted.value = true
  if (Object.values(errors.value).some(Boolean)) return

  const result = await auth.register(
    values.fullName.trim(),
    values.email.trim(),
    values.password,
  )
  if (!result.ok) return

  await router.push('/dashboard')
}
</script>

<template>
  <AuthShell title="ثبت‌نام" subtitle="حساب تازه بسازید و کتابخانه‌تان را شروع کنید">
    <form class="login-form" aria-label="فرم ثبت‌نام" novalidate @submit.prevent="handleSubmit">
      <FormField
        v-model="values.fullName"
        label="نام و نام خانوادگی"
        name="fullName"
        autocomplete="name"
        placeholder="مثلاً سارا محمدی"
        :error="visibleError('fullName')"
        @blur="touched.fullName = true"
      />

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
        autocomplete="new-password"
        placeholder="حداقل ۸ کاراکتر"
        :error="visibleError('password')"
        @blur="touched.password = true"
      />

      <FormField
        v-model="values.confirm"
        label="تکرار رمز عبور"
        name="confirm"
        type="password"
        autocomplete="new-password"
        placeholder="••••••••"
        :error="visibleError('confirm')"
        @blur="touched.confirm = true"
      />

      <button type="submit" class="submit" :disabled="auth.isLoading">
        {{ auth.isLoading ? 'در حال ساخت حساب…' : 'ساخت حساب' }}
      </button>

      <p v-if="auth.error" class="form-error" role="alert">{{ auth.error }}</p>
    </form>

    <template #footer>
      قبلاً ثبت‌نام کرده‌اید؟
      <RouterLink to="/login" class="link">ورود</RouterLink>
    </template>
  </AuthShell>
</template>
