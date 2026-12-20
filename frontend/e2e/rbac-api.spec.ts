import { expect, test } from '@playwright/test'

import { ACCOUNTS, API_URL, apiLogin, authHeaders } from './helpers'

const api = (path: string) => `${API_URL}/api/v1${path}`

test.describe('server side RBAC (direct API calls, no UI)', () => {
  test('every admin endpoint rejects a member with 403', async ({ request }) => {
    const token = await apiLogin(request, ACCOUNTS.member.email, ACCOUNTS.member.password)
    const headers = authHeaders(token)

    for (const path of [
      '/admin/stats',
      '/admin/users',
      '/admin/books',
      '/admin/roles',
      '/admin/permissions',
      '/admin/audit',
    ]) {
      const response = await request.get(api(path), { headers })
      expect(response.status(), `GET ${path}`).toBe(403)
      const body = (await response.json()) as { detail: string }
      expect(body.detail).toContain('مجوز')
    }

    const writeAttempts = [
      request.post(api('/admin/books'), {
        headers,
        data: { title: 'x', author: 'y', publisher: 'z', category: 'رمان', price: 1000 },
      }),
      request.delete(api('/admin/books/kb01'), { headers }),
      request.put(api('/admin/users/1/roles'), { headers, data: { roleKeys: ['super_admin'] } }),
      request.post(api('/admin/roles'), { headers, data: { key: 'x', name: 'x' } }),
    ]
    for (const response of await Promise.all(writeAttempts)) {
      expect(response.status()).toBe(403)
    }
  })

  test('content manager can edit books but cannot read roles or change users', async ({
    request,
  }) => {
    const token = await apiLogin(request, ACCOUNTS.staff.email, ACCOUNTS.staff.password)
    const headers = authHeaders(token)

    // content_manager
    const created = await request.post(api('/admin/books'), {
      headers,
      data: {
        title: 'کتاب آزمایشی API',
        author: 'نویسنده آزمایشی',
        publisher: 'ناشر آزمایشی',
        category: 'رمان',
        price: 15000,
      },
    })
    expect(created.status()).toBe(201)
    const book = (await created.json()) as { id: string }

    // support_agent can read users, but not update them.
    expect((await request.get(api('/admin/users'), { headers })).status()).toBe(200)
    expect(
      (await request.patch(api('/admin/users/1'), { headers, data: { isActive: false } })).status(),
    ).toBe(403)

    // Neither of reza's roles grants roles.read / roles.manage.
    expect((await request.get(api('/admin/roles'), { headers })).status()).toBe(403)
    expect((await request.get(api('/admin/permissions'), { headers })).status()).toBe(403)

    // Clean up the book with the same content_manager role (books.delete).
    expect((await request.delete(api(`/admin/books/${book.id}`), { headers })).status()).toBe(204)
  })

  test('granting and removing a role changes API access immediately', async ({ request }) => {
    const adminHeaders = authHeaders(
      await apiLogin(request, ACCOUNTS.admin.email, ACCOUNTS.admin.password),
    )
    const users = (await (
      await request.get(api('/admin/users'), { headers: adminHeaders })
    ).json()) as { id: number; email: string }[]
    const sara = users.find((user) => user.email === ACCOUNTS.member.email)
    expect(sara, 'seeded member sara must exist').toBeTruthy()

    // Before the grant the member token cannot read books.
    const memberToken = await apiLogin(request, ACCOUNTS.member.email, ACCOUNTS.member.password)
    expect(
      (await request.get(api('/admin/books'), { headers: authHeaders(memberToken) })).status(),
    ).toBe(403)

    // Grant content_manager.
    const grant = await request.put(api(`/admin/users/${sara!.id}/roles`), {
      headers: adminHeaders,
      data: { roleKeys: ['content_manager', 'member'] },
    })
    expect(grant.status()).toBe(200)
    expect((await grant.json()).roles).toEqual(expect.arrayContaining(['content_manager', 'member']))

    // The same token now passes books.read but still fails roles.read.
    expect(
      (await request.get(api('/admin/books'), { headers: authHeaders(memberToken) })).status(),
    ).toBe(200)
    expect(
      (await request.get(api('/admin/roles'), { headers: authHeaders(memberToken) })).status(),
    ).toBe(403)

    // Take the role back.
    const revoke = await request.put(api(`/admin/users/${sara!.id}/roles`), {
      headers: adminHeaders,
      data: { roleKeys: ['member'] },
    })
    expect(revoke.status()).toBe(200)
    expect(
      (await request.get(api('/admin/books'), { headers: authHeaders(memberToken) })).status(),
    ).toBe(403)

    // Both changes are in the audit trail.
    const audit = (await (
      await request.get(api('/admin/audit'), { headers: adminHeaders })
    ).json()) as { action: string; entityId: string }[]
    const roleEvents = audit.filter(
      (entry) => entry.action === 'user.roles.updated' && entry.entityId === String(sara!.id),
    )
    expect(roleEvents.length).toBeGreaterThanOrEqual(2)
  })

  test('the last active super admin cannot lose the role', async ({ request }) => {
    const headers = authHeaders(
      await apiLogin(request, ACCOUNTS.admin.email, ACCOUNTS.admin.password),
    )
    const users = (await (
      await request.get(api('/admin/users'), { headers })
    ).json()) as { id: number; email: string }[]
    const admin = users.find((user) => user.email === ACCOUNTS.admin.email)

    const response = await request.put(api(`/admin/users/${admin!.id}/roles`), {
      headers,
      data: { roleKeys: ['member'] },
    })
    expect(response.status()).toBe(400)
    expect((await response.json()).detail).toContain('مدیر سیستم')
  })

  test('custom roles can be created, re-scoped and deleted; system roles are locked', async ({
    request,
  }) => {
    const headers = authHeaders(
      await apiLogin(request, ACCOUNTS.admin.email, ACCOUNTS.admin.password),
    )
    const key = `e2e_role_${Date.now()}`

    const created = await request.post(api('/admin/roles'), {
      headers,
      data: { key, name: 'نقش آزمایشی', permissions: ['books.read'] },
    })
    expect(created.status()).toBe(201)
    const role = (await created.json()) as { id: number; permissions: string[] }

    // Duplicate key is rejected.
    const duplicate = await request.post(api('/admin/roles'), {
      headers,
      data: { key, name: 'تکراری' },
    })
    expect(duplicate.status()).toBe(409)

    const updated = await request.put(api(`/admin/roles/${role.id}/permissions`), {
      headers,
      data: { permissions: ['books.read', 'audit.read'] },
    })
    expect(updated.status()).toBe(200)
    expect((await updated.json()).permissions).toHaveLength(2)

    expect((await request.delete(api(`/admin/roles/${role.id}`), { headers })).status()).toBe(204)

    // System role guards.
    const roles = (await (
      await request.get(api('/admin/roles'), { headers })
    ).json()) as { id: number; key: string }[]
    const superAdmin = roles.find((item) => item.key === 'super_admin')
    expect(
      (
        await request.put(api(`/admin/roles/${superAdmin!.id}/permissions`), {
          headers,
          data: { permissions: ['stats.read'] },
        })
      ).status(),
    ).toBe(400) // super_admin permissions are locked
    expect((await request.delete(api(`/admin/roles/${superAdmin!.id}`), { headers })).status()).toBe(
      409,
    )
  })
})
