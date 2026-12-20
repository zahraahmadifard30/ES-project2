import { apiRequest, queryString } from '@/api/client'
import type { ApiBook, BookPage } from '@/api/catalog'

export type AdminRole = 'user' | 'publisher' | 'admin'

export interface AdminOrder {
  code: string
  customerEmail: string
  total: number
  status: string
  createdAt: string
  bookCount: number
}

export interface AdminStats {
  totalBooks: number
  totalUsers: number
  totalOrders: number
  revenue: number
  totalLibraryItems: number
  recentOrders: AdminOrder[]
}

export interface AdminUser {
  id: number
  email: string
  fullName: string
  role: AdminRole
  isActive: boolean
  createdAt: string
  libraryCount: number
  orderCount: number
  /** RBAC role keys (FEAT-027); the legacy `role` column stays for compatibility. */
  roles: string[]
}

export interface AdminBookInput {
  title: string
  author: string
  translator?: string | null
  publisher: string
  category: string
  price: number
  discountPercent?: number | null
  isNew?: boolean
  isBestseller?: boolean
  isSpecialOffer?: boolean
  description?: string
  toc?: string[]
  sample?: string
}

export interface AdminBookQuery {
  q?: string
  page?: number
  pageSize?: number
}

export function fetchAdminStats(): Promise<AdminStats> {
  return apiRequest<AdminStats>('/api/v1/admin/stats')
}

export function fetchAdminBooks(query: AdminBookQuery = {}): Promise<BookPage> {
  return apiRequest<BookPage>(
    `/api/v1/admin/books${queryString({
      q: query.q,
      page: query.page,
      pageSize: query.pageSize,
    })}`,
  )
}

export function createAdminBook(input: AdminBookInput): Promise<ApiBook> {
  return apiRequest<ApiBook>('/api/v1/admin/books', { method: 'POST', body: input })
}

export function updateAdminBook(
  bookId: string,
  input: Partial<AdminBookInput>,
): Promise<ApiBook> {
  return apiRequest<ApiBook>(`/api/v1/admin/books/${encodeURIComponent(bookId)}`, {
    method: 'PUT',
    body: input,
  })
}

export function deleteAdminBook(bookId: string): Promise<void> {
  return apiRequest<void>(`/api/v1/admin/books/${encodeURIComponent(bookId)}`, {
    method: 'DELETE',
  })
}

export function fetchAdminUsers(): Promise<AdminUser[]> {
  return apiRequest<AdminUser[]>('/api/v1/admin/users')
}

export function updateAdminUser(
  userId: number,
  input: { role?: AdminRole; isActive?: boolean },
): Promise<AdminUser> {
  return apiRequest<AdminUser>(`/api/v1/admin/users/${userId}`, {
    method: 'PATCH',
    body: input,
  })
}
