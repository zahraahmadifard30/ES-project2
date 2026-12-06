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
  const permissions = computed<string[]>(() => user.value?.permissions ?? [])
  const roles = computed<string[]>(() => user.value?.roles ?? [])

  /** Sessions stored before FEAT-027 carry no permission list at all. */
  function hasPermissionData(): boolean {
    return Array.isArray(user.value?.permissions)
  }

  /** Permission check used only to build menus; the API re-checks every call. */
  function can(permission: string): boolean {
    if (!hasPermissionData()) return true
    return permissions.value.includes(permission)
  }

  const isAdmin = computed(() =>
    hasPermissionData() ? permissions.value.includes('dashboard.view') : user.value?.role === 'admin',
  )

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
    permissions,
    roles,
    can,
    login,
    register,
    logout,
    restore,
  }
})
