<script setup lang="ts">
import { computed, ref } from 'vue'

const props = withDefaults(
  defineProps<{
    label: string
    name: string
    type?: string
    error?: string
    placeholder?: string
    ltr?: boolean
    autocomplete?: string
  }>(),
  { type: 'text', error: '', placeholder: '', ltr: false, autocomplete: 'off' },
)

const emit = defineEmits<{ (event: 'blur', payload: FocusEvent): void }>()

const model = defineModel<string>({ default: '' })

const revealed = ref(false)

const fieldId = computed(() => `field-${props.name}`)
const errorId = computed(() => `${fieldId.value}-error`)
const isPassword = computed(() => props.type === 'password')
const inputType = computed(() => (isPassword.value && revealed.value ? 'text' : props.type))
</script>

<template>
  <div class="field">
    <label :for="fieldId">{{ label }}</label>

    <div class="input-wrap">
      <input
        :id="fieldId"
        v-model="model"
        class="input"
        :class="{ 'has-toggle': isPassword, invalid: Boolean(error) }"
        :name="name"
        :type="inputType"
        :placeholder="placeholder"
        :autocomplete="autocomplete"
        :dir="ltr || isPassword ? 'ltr' : undefined"
        :aria-invalid="error ? 'true' : 'false'"
        :aria-describedby="error ? errorId : undefined"
        @blur="emit('blur', $event)"
      />

      <button
        v-if="isPassword"
        type="button"
        class="eye"
        :aria-label="revealed ? 'مخفی کردن رمز' : 'نمایش رمز'"
        :aria-controls="fieldId"
        @click="revealed = !revealed"
      >
        <svg
          v-if="revealed"
          width="18"
          height="18"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"
        >
          <path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7-10-7-10-7Z" />
          <circle cx="12" cy="12" r="3" />
          <path d="m3 3 18 18" />
        </svg>
        <svg
          v-else
          width="18"
          height="18"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"
        >
          <path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7-10-7-10-7Z" />
          <circle cx="12" cy="12" r="3" />
        </svg>
      </button>
    </div>

    <p v-if="error" :id="errorId" class="error" role="alert">{{ error }}</p>
  </div>
</template>
