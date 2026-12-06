import { beforeEach, describe, expect, it } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'

import { useAuthStore, type AuthUser } from '@/stores/auth'

function userWith(overrides: Partial<AuthUser>): AuthUser {
  return {
    id: 1,
    email: 'user@example.com',
    fullName: 'کاربر آزمون',
    role: 'user',
    createdAt: '2026-01-01T10:00:00Z',
    roles: [],
    permissions: [],
    ...overrides,
  }
}

describe('auth store permissions (FEAT-027)', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
  })

  it('grants exactly the permissions the API reported', () => {
    const auth = useAuthStore()
    auth.user = userWith({
      role: 'admin',
      roles: ['content_manager'],
      permissions: ['dashboard.view', 'stats.read', 'books.read'],
    })

    expect(auth.can('books.read')).toBe(true)
    expect(auth.can('roles.manage')).toBe(false)
    expect(auth.can('users.read')).toBe(false)
    expect(auth.isAdmin).toBe(true)
    expect(auth.roles).toEqual(['content_manager'])
  })

  it('keeps a member out of the admin console', () => {
    const auth = useAuthStore()
    auth.user = userWith({
      roles: ['member'],
      permissions: ['library.read', 'wallet.read', 'orders.create'],
    })

    expect(auth.isAdmin).toBe(false)
    expect(auth.can('library.read')).toBe(true)
    expect(auth.can('stats.read')).toBe(false)
  })

  it('still opens the console for sessions stored before RBAC existed', () => {
    const auth = useAuthStore()
    auth.user = userWith({ role: 'admin', permissions: undefined, roles: undefined })

    expect(auth.isAdmin).toBe(true)
    expect(auth.can('roles.manage')).toBe(true)
  })
})
