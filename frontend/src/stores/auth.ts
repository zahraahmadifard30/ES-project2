import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import {
  fetchCurrentUser,
  login as loginRequest,
  register as registerRequest,
  type AuthUser,
} from '@/api/auth'
import { ApiError, readStoredToken, writeStoredToken } from '@/api/client'

export type { AuthUser }

export interface AuthResult {
  ok: boolean
  message?: string
}

function messageOf(error: unknown, fallback: string): string {
  return error instanceof ApiError ? error.message : fallback
}

/** API-backed session store (FEAT-001 / FEAT-025). */
export const useAuthStore = defineStore('auth', () => {
  const user = ref<AuthUser | null>(null)
  const token = ref<string | null>(readStoredToken())
  const isLoading = ref(false)
  const error = ref('')

  const isAuthenticated = computed(() => Boolean(token.value && user.value))
  const isAdmin = computed(() => user.value?.role === 'admin')

  function applySession(accessToken: string, nextUser: AuthUser) {
    token.value = accessToken
    user.value = nextUser
    writeStoredToken(accessToken)
    error.value = ''
  }

  async function login(email: string, password: string): Promise<AuthResult> {
    isLoading.value = true
    error.value = ''
    try {
      const session = await loginRequest(email, password)
      applySession(session.accessToken, session.user)
      return { ok: true }
    } catch (cause) {
      error.value = messageOf(cause, 'ورود ناموفق بود. دوباره تلاش کنید.')
      return { ok: false, message: error.value }
    } finally {
      isLoading.value = false
    }
  }

  async function register(
    fullName: string,
    email: string,
    password: string,
  ): Promise<AuthResult> {
    isLoading.value = true
    error.value = ''
    try {
      const session = await registerRequest(fullName, email, password)
      applySession(session.accessToken, session.user)
      return { ok: true }
    } catch (cause) {
      error.value = messageOf(cause, 'ثبت‌نام ناموفق بود. دوباره تلاش کنید.')
      return { ok: false, message: error.value }
    } finally {
      isLoading.value = false
    }
  }

  function logout() {
    user.value = null
    token.value = null
    error.value = ''
    writeStoredToken(null)
  }

  /** Re-hydrate the session from the stored token on first load. */
  async function restore(): Promise<void> {
    if (!token.value) return
    try {
      user.value = await fetchCurrentUser()
    } catch {
      logout()
    }
  }

  return {
    user,
    token,
    isLoading,
    error,
    isAuthenticated,
    isAdmin,
    login,
    register,
    logout,
    restore,
  }
})
