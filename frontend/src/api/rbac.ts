import { apiRequest } from '@/api/client'

export interface AdminPermission {
  key: string
  label: string
  group: string
  description: string
}

export interface RbacRole {
  id: number
  key: string
  name: string
  description: string
  isSystem: boolean
  isActive: boolean
  permissions: string[]
  userCount: number
}

export interface AuditEntry {
  id: number
  actorEmail: string
  action: string
  entityType: string
  entityId: string
  detail: string
  createdAt: string
}

export function fetchRoles(): Promise<RbacRole[]> {
  return apiRequest<RbacRole[]>('/api/v1/admin/roles')
}

export function fetchPermissions(): Promise<AdminPermission[]> {
  return apiRequest<AdminPermission[]>('/api/v1/admin/permissions')
}

export function createRole(input: {
  key: string
  name: string
  description?: string
  permissions?: string[]
}): Promise<RbacRole> {
  return apiRequest<RbacRole>('/api/v1/admin/roles', { method: 'POST', body: input })
}

export function updateRole(
  roleId: number,
  input: { name?: string; description?: string; isActive?: boolean },
): Promise<RbacRole> {
  return apiRequest<RbacRole>(`/api/v1/admin/roles/${roleId}`, { method: 'PATCH', body: input })
}

export function setRolePermissions(
  roleId: number,
  permissions: string[],
): Promise<RbacRole> {
  return apiRequest<RbacRole>(`/api/v1/admin/roles/${roleId}/permissions`, {
    method: 'PUT',
    body: { permissions },
  })
}

export function deleteRole(roleId: number): Promise<void> {
  return apiRequest<void>(`/api/v1/admin/roles/${roleId}`, { method: 'DELETE' })
}

export function assignUserRoles(
  userId: number,
  roleKeys: string[],
): Promise<{ id: number; roles: string[] }> {
  return apiRequest<{ id: number; roles: string[] }>(`/api/v1/admin/users/${userId}/roles`, {
    method: 'PUT',
    body: { roleKeys },
  })
}

export function fetchAuditLog(limit = 50): Promise<AuditEntry[]> {
  return apiRequest<AuditEntry[]>(`/api/v1/admin/audit?limit=${limit}`)
}
