import { beforeEach, describe, expect, it } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'

import router from '@/router'
import { useAuthStore } from '@/stores/auth'

function signIn(role: 'user' | 'admin') {
  const auth = useAuthStore()
  auth.token = 'token'
  auth.user = {
    id: role === 'admin' ? 2 : 1,
    email: `${role}@example.com`,
    fullName: role === 'admin' ? 'مدیر کتابخانه' : 'سارا محمدی',
    role,
    createdAt: '2026-01-01T10:00:00Z',
  }
}

describe('router guard', () => {
  beforeEach(async () => {
    setActivePinia(createPinia())
    await router.push('/login')
  })

  it('keeps guests on the public landing page', async () => {
    await router.push('/')

    expect(router.currentRoute.value.path).toBe('/')
  })

  it('sends a signed-in reader from the landing page to the user panel', async () => {
    signIn('user')

    await router.push('/')

    expect(router.currentRoute.value.path).toBe('/dashboard')
  })

  it('sends an administrator from the landing page to the console', async () => {
    signIn('admin')

    await router.push('/')

    expect(router.currentRoute.value.path).toBe('/admin')
  })

  it('still guards the console against readers', async () => {
    signIn('user')

    await router.push('/admin')

    expect(router.currentRoute.value.path).toBe('/dashboard')
  })
})
